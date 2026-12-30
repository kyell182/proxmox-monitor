"""The settings of the second AI, as sent and as shown."""
from pydantic import Field, field_validator

from shared.api_model import ApiModel
from shared.settings import clean_ai_url
from shared.settings.review import HIGHEST_ATTEMPTS


class ReviewInput(ApiModel):
    enabled: bool
    # Empty: the same address and key as the assistant.
    url: str = Field(default="", max_length=500)
    model: str = Field(default="", max_length=200)
    # Empty keeps the stored one.
    key: str = Field(default="", max_length=500)
    own_rules: str = Field(default="", max_length=2000)
    max_attempts: int = Field(default=3, ge=1, le=HIGHEST_ATTEMPTS)

    @field_validator("url")
    @classmethod
    def _safe_address(cls, url: str) -> str:
        return clean_ai_url(url) if url.strip() else ""

    @field_validator("model", "key", "own_rules")
    @classmethod
    def _trimmed(cls, value: str) -> str:
        return value.strip()


class ReviewView(ApiModel):
    """The reviewer as the page may see it: never the key."""

    enabled: bool
    url: str
    model: str
    has_key: bool
    own_rules: str
    max_attempts: int
    # Set in server/.env, so only changed there.
    model_from_environment: bool
    attempts_from_environment: bool
