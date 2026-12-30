"""The AI model as the settings page sends it and gets it back."""
from pydantic import Field, field_validator

from shared.api_model import ApiModel
from shared.settings import clean_ai_url


class AiInput(ApiModel):
    url: str = Field(max_length=500)
    model: str = Field(min_length=1, max_length=200)
    # Empty keeps the stored one.
    key: str = Field(default="", max_length=500)

    @field_validator("url")
    @classmethod
    def _safe_address(cls, url: str) -> str:
        return clean_ai_url(url)

    @field_validator("model", "key")
    @classmethod
    def _trimmed(cls, value: str) -> str:
        return value.strip()


class AiView(ApiModel):
    """The AI model as the page may see it: never the key."""

    url: str
    model: str
    has_key: bool
    # Set in server/.env, so only changed there.
    from_environment: bool = False
