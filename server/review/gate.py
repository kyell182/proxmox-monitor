"""The one door other parts use: judge a new proposal, and refuse approval without a passing judgement."""

import asyncio
import logging

from actions.rules.planning import Refusal
from assistant.chat_client import ChatError
from review.asking import Asking
from review.attempts import RecentTallies, Tally
from review.configuration.setting import ReviewSetting
from review.model import Review
from review.reviewer import ModelReviewer, UnreadableReview
from review.subject import subject_of

SECONDS_ALLOWED = 120
NOT_REVIEWED = ("De controle-AI is niet bereikbaar of gaf een onleesbaar antwoord, dus er is niets klaargezet. "
                "Probeer niet opnieuw; zeg de gebruiker dat de controle niet lukt.")
EXHAUSTED = ("De controle heeft dit al {most} keer afgekeurd. Stel hiervoor niets meer voor; zeg de gebruiker "
             "waarom het is afgekeurd.")
NOT_PASSED = "Dit voorstel is niet door de controle gekomen en kan niet goedgekeurd worden. Vraag het opnieuw."


class Blocked(Refusal):
    """The reviewer said no. A page can show each point; an AI gets the sentence."""

    def __init__(self, message: str, review: Review) -> None:
        super().__init__(message)
        self.rejected = [item for item in review.judgements if item.verdict == "afgekeurd"]


class ReviewGate:
    def __init__(self, setting: ReviewSetting, tallies: RecentTallies | None = None) -> None:
        self.setting = setting
        self._tallies = tallies or RecentTallies()

    async def judged(self, proposal, asking: Asking | None):
        """The proposal with its judgement; a rejected one is blocked. Unchanged while reviewing is off."""
        if not self.setting.is_on():
            return proposal
        tally = asking.tally if asking else self._tallies.of(proposal.asked_by, proposal.action.kind)
        most = self.setting.max_attempts()
        if tally.used() >= most:
            raise Refusal(EXHAUSTED.format(most=most))
        review = await self._review(proposal, asking or Asking())
        return self._outcome(proposal, review, tally)

    def require_passed(self, proposal) -> None:
        if self.setting.is_on() and (proposal.review is None or proposal.review.verdict == "afgekeurd"):
            raise Refusal(NOT_PASSED)

    def blocked_message(self, review: Review) -> str:
        """What the first AI is told, so that it can improve."""
        reasons = " ".join(f"{item.criterion}: {item.reason}" for item in review.judgements if item.verdict == "afgekeurd")
        return f"Afgekeurd door de controle, er is niets klaargezet. {reasons} Verbeter alleen als dat kan binnen de vraag."

    async def _review(self, proposal, asking: Asking) -> Review:
        try:
            client, model = await self.setting.client()
            reviewer = ModelReviewer(client, model)
            return await asyncio.wait_for(
                reviewer.review(subject_of(proposal, asking.questions), self.setting.own_rules(), asking.exercise),
                SECONDS_ALLOWED)
        except (ChatError, UnreadableReview, TimeoutError) as error:
            logging.getLogger(__name__).warning("The review failed: %r", error)
            raise Refusal(NOT_REVIEWED) from error

    @staticmethod
    def _outcome(proposal, review: Review, tally: Tally):
        if review.verdict != "afgekeurd":
            tally.passed()
            return proposal.model_copy(update={"review": review})
        tally.add()
        return proposal.model_copy(update={"review": review, "state": "blocked"})
