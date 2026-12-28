"""Why a proposal is made: what the person asked, and the attempts left for it."""

from dataclasses import dataclass, field

from review.attempts import QuestionTally, Tally

QUESTIONS_SHOWN = 3


@dataclass(frozen=True)
class Asking:
    # The last questions, so that "do it then" can be understood. Never what an AI answered.
    questions: tuple[str, ...] = ()
    tally: Tally = field(default_factory=QuestionTally)
    # Ticked in the form by an administrator: the errors in this exercise are meant.
    exercise: bool = False

    @staticmethod
    def about(questions: list[str]) -> "Asking":
        return Asking(tuple(questions[-QUESTIONS_SHOWN:]))
