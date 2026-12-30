"""The webhook as the settings page sends it and gets it back."""
from urllib.parse import urlparse

from pydantic import Field, field_validator

from shared.api_model import ApiModel
from shared.settings import is_private_host

MIN_SECRET_LENGTH = 16
BAD_URL = "Geef een adres dat met https:// begint (http mag alleen binnen het eigen netwerk)"
BAD_SECRET = f"Kies een geheim van minstens {MIN_SECRET_LENGTH} letters, cijfers of leestekens, zonder spaties"


class WebhookInput(ApiModel):
    url: str = Field(max_length=500)
    # Empty keeps the stored one.
    secret: str = Field(default="", max_length=200)
    # Also tell when a proposal of an AI waits for a decision.
    tells_proposals: bool = True

    @field_validator("url")
    @classmethod
    def _safe_address(cls, url: str) -> str:
        parsed = urlparse(url.strip())
        host = parsed.hostname or ""
        # A name without a dot, such as that of a container, only exists inside the own network.
        inside = is_private_host(host) or "." not in host
        if not host or not (parsed.scheme == "https" or (parsed.scheme == "http" and inside)):
            raise ValueError(BAD_URL)
        return url.strip()

    @field_validator("secret")
    @classmethod
    def _fits_in_a_header(cls, secret: str) -> str:
        # Printable ASCII without spaces.
        if secret and (len(secret) < MIN_SECRET_LENGTH or not all("!" <= char <= "~" for char in secret)):
            raise ValueError(BAD_SECRET)
        return secret


class WebhookView(ApiModel):
    """The webhook as the page may see it: never the secret."""

    url: str
    tells_proposals: bool
    # Why the last message could not be delivered; None when it went well.
    last_error: str | None = None
