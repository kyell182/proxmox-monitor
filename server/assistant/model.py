"""What goes back and forth between the page and the assistant."""
from typing import Literal

from pydantic import Field

from shared.api_model import ApiModel

MAX_MESSAGES = 12
MAX_MESSAGE_LENGTH = 4000


class Message(ApiModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=MAX_MESSAGE_LENGTH)
    # What the monitor itself noted under an earlier answer.
    check: str = Field(default="", max_length=MAX_MESSAGE_LENGTH)


class Question(ApiModel):
    """The new question last, with what was said before it: the server keeps no conversations."""

    messages: list[Message] = Field(min_length=1, max_length=MAX_MESSAGES)
    # None is the model from the settings.
    model: str | None = None
    # The location the person looks at; None is all of them.
    location: str | None = None
    # How far the clock of the browser is ahead of UTC, for the time the model can ask.
    utc_offset_minutes: int = Field(default=0, ge=-14 * 60, le=14 * 60)


class Location(ApiModel):
    id: str
    name: str
    # Whether something can be proposed and carried out here.
    can_propose: bool


class AssistantInfo(ApiModel):
    model: str
    models: list[str]
    locations: list[Location] = []
