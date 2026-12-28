"""Asks the second model for its judgement. It gets no tools: it can only answer."""

import json

from assistant.chat_client import ChatClient, Reply
from review.criteria import Criterion
from review.instructions import criteria_for, instructions
from review.model import VERDICTS, Judgement, Review

LONGEST_REASON = 300


class UnreadableReview(Exception):
    """The model did not answer the way it was asked, so nothing was judged."""


class ModelReviewer:
    def __init__(self, client: ChatClient, model: str) -> None:
        self._client = client
        self._model = model

    async def review(self, subject: dict, own_rules: str = "", exercise: bool = False) -> Review:
        criteria = criteria_for(own_rules)
        messages = [{"role": "system", "content": instructions(criteria, exercise)},
                    {"role": "user", "content": json.dumps(subject, ensure_ascii=False)}]
        reply = Reply()
        async for _ in self._client.stream(self._model, messages, [], reply):
            pass
        judgements = _judgements(reply.text, criteria)
        worst = max((judgement.verdict for judgement in judgements), key=VERDICTS.index)
        return Review(verdict=worst, judgements=judgements, model=self._model)


def _judgements(text: str, criteria: tuple[Criterion, ...]) -> list[Judgement]:
    """Every criterion exactly once, or nothing at all: a skipped one must not count as passed."""
    try:
        found = json.loads(text[text.index("{"):text.rindex("}") + 1])["criteria"]
        by_number = {int(item["nr"]): item for item in found}
        if len(found) != len(criteria) or set(by_number) != set(range(1, len(criteria) + 1)):
            raise UnreadableReview
        return [_judgement(criterion, by_number[number]) for number, criterion in enumerate(criteria, 1)]
    except (ValueError, KeyError, TypeError) as error:
        raise UnreadableReview from error


def _judgement(criterion: Criterion, item: dict) -> Judgement:
    return Judgement(criterion=criterion.title, verdict=item["oordeel"], reason=str(item.get("reden", ""))[:LONGEST_REASON])
