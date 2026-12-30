"""A Proxmox connection as the page sends it, as it is shown and as it is stored."""
import ssl
from dataclasses import dataclass

from pydantic import Field, field_validator

from sites.model import ApiModel

MAX_ADDRESSES = 8


class ConnectionInput(ApiModel):
    """What the settings page sends for one Proxmox cluster or standalone server."""

    name: str = Field(min_length=1, max_length=60)
    urls: list[str] = Field(min_length=1, max_length=MAX_ADDRESSES)
    token_id: str = Field(min_length=1, max_length=200)
    # Empty when editing means: keep the stored one.
    token_secret: str = Field(default="", max_length=200)
    ca_pem: str = Field(default="", max_length=20_000)
    always_on_tag: str = Field(default="always-on", max_length=40)

    @field_validator("name", "token_id", "token_secret", "ca_pem", "always_on_tag")
    @classmethod
    def trim(cls, value: str) -> str:
        return value.strip()

    @field_validator("urls")
    @classmethod
    def https_addresses(cls, urls: list[str]) -> list[str]:
        cleaned = [url.strip().rstrip("/") for url in urls if url.strip()]
        # The token travels in every request, so it never goes over plain http.
        if not cleaned or not all(url.startswith("https://") for url in cleaned):
            raise ValueError("Elk adres moet met https:// beginnen")
        return cleaned

    @field_validator("ca_pem")
    @classmethod
    def readable_certificate(cls, pem: str) -> str:
        if pem.strip():
            try:
                ssl.create_default_context(cadata=pem.strip())
            except (ssl.SSLError, ValueError) as error:
                raise ValueError("Het certificaat is niet leesbaar; plak het hele bestand, met BEGIN en END") from error
        return pem.strip()


class ConnectionView(ApiModel):
    """A connection as the page shows it. The secret is never part of it."""

    id: str
    name: str
    urls: list[str]
    token_id: str
    ca_pem: str
    always_on_tag: str
    secret_readable: bool = True
    from_environment: bool = False


class CheckResult(ApiModel):
    ok: bool
    message: str


@dataclass(frozen=True)
class StoredConnection:
    id: str
    name: str
    urls: tuple[str, ...]
    token_id: str
    encrypted_secret: str
    ca_pem: str
    always_on_tag: str
    # Goes up with every change, so the reader knows it has to connect again.
    revision: int = 1
