import asyncio

import pytest

from actions.ai_tools import AiActions
from assistant.chat_client import ToolCall
from assistant.conversation import Conversation
from assistant.model import Message
from assistant.toolbox import Toolbox
from tests.actions.test_actions import FakeProxmox, service_with


class Model:
    """Answers with the given replies one after the other."""

    def __init__(self, *replies) -> None:
        self._replies = list(replies)
        self.histories: list[list[dict]] = []

    async def stream(self, model, history, definitions, reply):
        self.histories.append(list(history))
        said = self._replies.pop(0)
        if isinstance(said, ToolCall):
            reply.tool_calls[0] = said
            return
        reply.text = said
        yield said


def checks(tmp_path, model: Model, *messages: Message) -> list[str]:
    toolbox = Toolbox(None, AiActions(service_with(FakeProxmox(), tmp_path), "assistent"))

    async def run():
        return [event async for event in Conversation(model, toolbox).answer("qwen", list(messages))]

    return [event["text"] for event in asyncio.run(run()) if event["type"] == "check"]


def ask(text: str) -> Message:
    return Message(role="user", content=text)


@pytest.mark.parametrize("question, answer", [
    ("Verwijder web-01.", "Het voorstel staat klaar, voorstel-ID 8Vd2."), ("web-01", "Hij is verwijderd."),
])
def test_says_so_when_the_model_only_claims_it(tmp_path, question, answer):
    assert checks(tmp_path, Model(answer, answer), ask(question))[0].startswith("Bij dit antwoord is niets klaargezet")


def test_sends_an_empty_claim_back_once(tmp_path):
    call = ToolCall("1", "stel_containers_voor", '{"besturingssysteem": "debian-13", "aantal": 1, "naam": "web"}')
    model = Model("Het voorstel staat klaar.", call, "Nu echt.")
    assert checks(tmp_path, model, ask("Maak een container"))[0].startswith("Klaargezet onder Voorstellen")
    assert model.histories[1][-1]["content"].startswith("[Controle van de monitor]")


@pytest.mark.parametrize("question, answer", [
    ("Stel 1 container voor.", "Voorstel ingediend."),
    ("En nu?", "Klaar. [Controle van de monitor: Dit voorstel wacht op goedkeuring.]"),
])
def test_sends_back_a_claim_that_needs_no_order_or_copies_the_monitor(tmp_path, question, answer):
    model = Model(answer, "Er is niets klaargezet.")
    checks(tmp_path, model, ask(question))
    assert model.histories[1][-1]["content"].startswith("[Controle van de monitor]")


def test_names_what_was_really_proposed(tmp_path):
    call = ToolCall("1", "stel_containers_voor", '{"besturingssysteem": "debian-13", "aantal": 1, "naam": "web"}')
    noted = checks(tmp_path, Model(call, "Staat klaar."), ask("Maak een container"))
    assert noted == ["Klaargezet onder Voorstellen (containers: web-01). Er gebeurt pas iets na goedkeuring."]


def test_adds_nothing_to_an_ordinary_answer(tmp_path):
    assert checks(tmp_path, Model("Alles draait goed."), ask("Is er iets mis?")) == []


def test_the_model_sees_the_note_under_its_earlier_answer(tmp_path):
    model = Model("Goed.")
    earlier = Message(role="assistant", content="Verwijderd.", check="Niets gebeurd.")
    checks(tmp_path, model, ask("Verwijder web-01"), earlier, ask("En nu?"))
    assert model.histories[0][2]["content"] == "Verwijderd.\n\n[Controle van de monitor: Niets gebeurd.]"
    assert "check" not in model.histories[0][1]
