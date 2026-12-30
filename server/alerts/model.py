"""Alert rules and the mail server, as they are sent and checked."""
import re
from typing import Annotated, Literal

from pydantic import AfterValidator, Field

from attention.model import Reason
from shared.api_model import ApiModel

ADDRESS = re.compile(r"^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+$")
RED_REASONS: list[Reason] = ["agent_offline", "node_offline", "always_on_stopped", "disk_failing", "pool_degraded", "pool_errors"]
MAX_DELAY_MINUTES = 7 * 24 * 60


def _checked_address(address: str) -> str:
    if not ADDRESS.match(address.strip()):
        raise ValueError(f"'{address}' is geen e-mailadres")
    return address.strip()


EmailAddress = Annotated[str, AfterValidator(_checked_address)]
Tag = Annotated[str, AfterValidator(lambda tag: tag.strip().lower())]


class AlertRuleInput(ApiModel):
    """What gets told, to whom and after how long."""

    name: str = Field(min_length=1, max_length=60)
    reasons: list[Reason] = Field(min_length=1, max_length=20)
    # Empty means every location.
    site_ids: list[str] = Field(default=[], max_length=100)
    # Empty means everything; else only problems of guests with one of these tags.
    tags: list[Tag] = Field(default=[], max_length=20)
    recipients: list[EmailAddress] = Field(default=[], max_length=20)
    delay_minutes: int = Field(default=5, ge=0, le=MAX_DELAY_MINUTES)
    send_resolved: bool = True
    # Also tell the webhook, next to or instead of the e-mail.
    use_webhook: bool = False
    # Also a notification on the devices that asked for them.
    use_push: bool = False
    is_enabled: bool = True


class AlertRule(AlertRuleInput):
    id: str


Security = Literal["starttls", "tls", "none"]


class MailServerInput(ApiModel):
    host: str = Field(min_length=1, max_length=200)
    port: int = Field(ge=1, le=65535)
    security: Security = "starttls"
    username: str = Field(default="", max_length=200)
    # Empty keeps the stored one.
    password: str = Field(default="", max_length=500)
    sender: EmailAddress


class MailServerView(ApiModel):
    """The mail server as the page may see it: never the password."""

    host: str
    port: int
    security: Security
    username: str
    sender: str
    has_password: bool
    # Why the last e-mail could not be sent; None when it went well.
    last_error: str | None = None


class MailServer(MailServerInput):
    """With the password readable, only for sending."""


class TestMail(ApiModel):
    recipient: EmailAddress
