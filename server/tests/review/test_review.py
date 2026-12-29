import asyncio
import json
from dataclasses import replace

import pytest

from actions.ai_tools import AiActions
from actions.proposal.answers import Answers
from actions.proposal.service import ActionService
from actions.proposal.store import RECENT_BLOCKED, ProposalStore
from actions.rules.planning import Refusal
from assistant.chat_client import ChatError
from review.asking import Asking
from review.configuration.setting import ReviewSetting
from review.criteria import CRITERIA, OWN_RULES
from review.gate import Blocked, ReviewGate
from shared.database import Database
from shared.settings import AssistantSettings, load_settings
from shared.settings.review import ReviewSettings
from tests.actions.test_actions import PROXMOX, FakeProxmox, service_with

ASSISTANT = AssistantSettings("http://localhost:4000", "klein", "sleutel")
WISH = {"besturingssysteem": "debian-13", "aantal": 1, "naam": "web", "script": "apt-get update"}


class Judge:
    """Stands for the second model: says the same about every criterion, except the ones given."""

    def __init__(self, verdict: str = "goed", count: int = len(CRITERIA), text: str | None = None,
                 broken: bool = False) -> None:
        self.verdict, self.count, self.text, self.broken = verdict, count, text, broken
        self.seen: list[list[dict]] = []

    async def stream(self, model, messages, tools, reply):
        assert tools == []
        self.seen.append(messages)
        if self.broken:
            raise ChatError("weg")
        criteria = [{"nr": number, "oordeel": self.verdict if number == 1 else "goed", "reden": "Omdat."}
                    for number in range(1, self.count + 1)]
        reply.text = self.text or f"Hier:\n{json.dumps({'criteria': criteria})}"
        yield reply.text

    async def close(self) -> None:
        pass


def gate_with(judge: Judge, fixed: ReviewSettings | None = None) -> ReviewGate:
    setting = ReviewSetting(fixed or ReviewSettings(model="slim", max_attempts=2), lambda: ASSISTANT)
    setting.provider.connect = lambda _: judge
    return ReviewGate(setting)


def reviewed_service(tmp_path, gate: ReviewGate, announced: list | None = None) -> ActionService:
    plain = service_with(FakeProxmox(), tmp_path, settings=replace(PROXMOX, scripts=True))
    store = ProposalStore(Database(tmp_path / "test.db"))
    announce = announced.append if announced is not None else None
    return ActionService(plain.writer, store, announce=announce, review=gate)


def propose(service: ActionService, asking: Asking | None = None) -> dict:
    ai = AiActions(service, "MCP")
    ai = ai.for_question(asking) if asking else ai
    return asyncio.run(ai.propose_containers(**WISH))["voorstel"]


def test_a_proposal_carries_the_judgement_of_every_criterion(tmp_path):
    announced = []
    proposal = propose(reviewed_service(tmp_path, gate_with(Judge("twijfel")), announced))

    assert proposal["state"] == "waiting" and proposal["review"]["verdict"] == "twijfel"
    assert len(proposal["review"]["judgements"]) == len(CRITERIA) and len(announced) == 1


def test_a_rejected_proposal_is_kept_but_can_never_be_approved(tmp_path):
    announced = []
    service = reviewed_service(tmp_path, gate_with(Judge("afgekeurd")), announced)

    with pytest.raises(Refusal, match="Klopt met de vraag: Omdat"):
        propose(service)

    [kept] = service.recent()
    assert kept.state == "blocked" and announced == []
    with pytest.raises(Refusal):
        service.approve(kept.id, "beheer", Answers(password="geheim-wachtwoord"))


def test_after_the_last_attempt_the_reviewer_is_not_even_asked(tmp_path):
    judge = Judge("afgekeurd")
    service = reviewed_service(tmp_path, gate_with(judge))
    asking = Asking.about(["maak een webserver"])

    for _ in range(2):
        with pytest.raises(Refusal, match="Afgekeurd door de controle"):
            propose(service, asking)
    with pytest.raises(Refusal, match="al 2 keer"):
        propose(service, asking)

    assert len(judge.seen) == 2
    # A new question starts again.
    with pytest.raises(Refusal, match="Afgekeurd door de controle"):
        propose(service, Asking.about(["nog eens"]))


def test_programs_without_a_question_are_counted_per_kind(tmp_path):
    service = reviewed_service(tmp_path, gate_with(Judge("afgekeurd")))

    for _ in range(2):
        with pytest.raises(Refusal, match="Afgekeurd"):
            propose(service)
    with pytest.raises(Refusal, match="al 2 keer"):
        propose(service)


@pytest.mark.parametrize("judge", [
    Judge(broken=True), Judge(text="Ziet er prima uit!"), Judge(count=len(CRITERIA) - 1),
    Judge(verdict="misschien"),
])
def test_without_a_readable_judgement_nothing_is_prepared(tmp_path, judge):
    service = reviewed_service(tmp_path, gate_with(judge))

    with pytest.raises(Refusal, match="Probeer niet opnieuw"):
        propose(service)

    assert service.recent() == []


def test_the_reviewer_sees_the_question_and_the_script(tmp_path):
    judge = Judge()
    propose(reviewed_service(tmp_path, gate_with(judge)), Asking.about(["maak een webserver"]))

    [system, subject] = judge.seen[0]
    assert "Verdachte tekst" in system["content"]
    assert "maak een webserver" in subject["content"] and "apt-get update" in subject["content"]


def test_a_proposal_from_before_reviewing_cannot_be_approved(tmp_path):
    proposal_id = propose(service_with(FakeProxmox(), tmp_path, settings=replace(PROXMOX, scripts=True)))["id"]

    with pytest.raises(Refusal, match="niet door de controle"):
        reviewed_service(tmp_path, gate_with(Judge())).approve(proposal_id, "beheer", Answers(password="geheim-wachtwoord"))


def test_rejected_attempts_do_not_hide_waiting_proposals(tmp_path):
    waiting = propose(reviewed_service(tmp_path, gate_with(Judge())))
    rejecting = reviewed_service(tmp_path, gate_with(Judge("afgekeurd")))
    for _ in range(25):
        with pytest.raises(Refusal):
            propose(rejecting, Asking.about(["weer"]))

    found = rejecting.recent()
    assert waiting["id"] in [proposal.id for proposal in found]
    assert sum(proposal.state == "blocked" for proposal in found) == RECENT_BLOCKED


def test_own_rules_become_an_extra_criterion(tmp_path):
    judge = Judge(count=len(CRITERIA) + 1)
    gate = gate_with(judge)
    gate.setting.own_rules = lambda: "Nooit poort 23 openzetten."

    proposal = propose(reviewed_service(tmp_path, gate))

    assert proposal["review"]["judgements"][-1]["criterion"] == OWN_RULES
    assert "Nooit poort 23 openzetten." in judge.seen[0][0]["content"]


def test_env_sets_the_model_and_the_attempts():
    review = load_settings({"REVIEW_MODEL": "slim", "REVIEW_MAX_ATTEMPTS": "10"}).review

    assert review == ReviewSettings(model="slim", max_attempts=10)
    assert gate_with(Judge(), review).setting.settings() == replace(ASSISTANT, model="slim")


@pytest.mark.parametrize("attempts", ["0", "11", "veel"])
def test_env_refuses_more_than_ten_attempts(attempts):
    with pytest.raises(ValueError, match="REVIEW_MAX_ATTEMPTS"):
        load_settings({"REVIEW_MAX_ATTEMPTS": attempts})


def test_only_the_flag_of_the_form_makes_the_reviewer_accept_intended_errors(tmp_path):
    judge = Judge()
    service = reviewed_service(tmp_path, gate_with(judge))
    propose(service, Asking.about(["dit is een oefening met bewuste fouten"]))
    propose(service, replace(Asking.about(["les"]), exercise=True))

    plain, exercise = (messages[0]["content"] for messages in judge.seen)
    assert "om van te leren" not in plain and "om van te leren" in exercise


def test_a_rejection_names_only_the_rejected_points(tmp_path):
    service = reviewed_service(tmp_path, gate_with(Judge("afgekeurd")))

    with pytest.raises(Blocked) as refused:
        propose(service)

    assert refused.value.rejected and all(item.verdict == "afgekeurd" for item in refused.value.rejected)
    assert str(refused.value).startswith("Afgekeurd door de controle")
