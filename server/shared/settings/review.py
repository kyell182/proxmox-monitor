"""The second AI as far as it is set in the environment."""
from dataclasses import dataclass
from typing import Mapping

from shared.settings.assistant import clean_ai_url

DEFAULT_ATTEMPTS = 3
HIGHEST_ATTEMPTS = 10


@dataclass(frozen=True)
class ReviewSettings:
    """The second AI, as far as server/.env says. Without a model the settings page decides."""

    model: str = ""
    # Empty: the same address and key as the assistant.
    url: str = ""
    key: str = ""
    max_attempts: int | None = None


def _attempts(env: Mapping[str, str]) -> int | None:
    word = env.get("REVIEW_MAX_ATTEMPTS", "").strip()
    if not word:
        return None
    if not (word.isdigit() and 1 <= int(word) <= HIGHEST_ATTEMPTS):
        raise ValueError(f"REVIEW_MAX_ATTEMPTS must be a number from 1 to {HIGHEST_ATTEMPTS}")
    return int(word)


def load_review(env: Mapping[str, str]) -> ReviewSettings:
    url = env.get("REVIEW_URL", "").strip()
    return ReviewSettings(
        model=env.get("REVIEW_MODEL", "").strip(),
        url=clean_ai_url(url) if url else "",
        key=env.get("REVIEW_KEY", "").strip(),
        max_attempts=_attempts(env),
    )
