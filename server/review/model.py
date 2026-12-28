"""What the second AI thought of a proposal."""

from typing import Literal

from shared.api_model import ApiModel

Verdict = Literal["goed", "twijfel", "afgekeurd"]
# From good to bad: the worst of the criteria is the verdict on the whole.
VERDICTS: tuple[Verdict, ...] = ("goed", "twijfel", "afgekeurd")


class Judgement(ApiModel):
    criterion: str
    verdict: Verdict
    reason: str = ""


class Review(ApiModel):
    verdict: Verdict
    judgements: list[Judgement]
    # Which model judged, for the log.
    model: str
