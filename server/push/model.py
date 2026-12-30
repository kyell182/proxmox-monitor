"""A device that wants push messages, and what the settings page sees of it."""
from urllib.parse import urlparse

from pydantic import field_validator

from shared.api_model import ApiModel

# The push services of the browsers. The server posts to the address a browser hands in, so only these.
PUSH_HOSTS = ("fcm.googleapis.com", "push.services.mozilla.com", "push.apple.com", "notify.windows.com")


class DeviceKeys(ApiModel):
    p256dh: str
    auth: str


class Device(ApiModel):
    """A browser that wants messages, as its push service describes it."""

    endpoint: str
    keys: DeviceKeys

    @field_validator("endpoint")
    @classmethod
    def _of_a_push_service(cls, endpoint: str) -> str:
        parsed = urlparse(endpoint)
        host = parsed.hostname or ""
        if parsed.scheme != "https" or not any(host == known or host.endswith(f".{known}") for known in PUSH_HOSTS):
            raise ValueError("Dit is geen bekende pushdienst van een browser")
        return endpoint


class PushSwitch(ApiModel):
    is_enabled: bool


class DeviceAddress(ApiModel):
    endpoint: str


class PushView(ApiModel):
    is_enabled: bool
    # What a browser needs to subscribe; empty while push is off.
    public_key: str = ""
    device_count: int = 0
    last_error: str | None = None
