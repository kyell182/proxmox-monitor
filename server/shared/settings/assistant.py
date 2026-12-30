"""Where the model of the assistant runs."""
from dataclasses import dataclass
from typing import Mapping
from urllib.parse import urlparse

from shared.settings.private_hosts import is_private_host


@dataclass(frozen=True)
class AssistantSettings:
    # An OpenAI-compatible API, for example `https://ai.school.example/v1`.
    url: str
    model: str
    key: str = ""


def clean_ai_url(address: str) -> str:
    # Documentation of a gateway often shows the full address of one call; only the start is needed.
    url = address.strip().rstrip("/").removesuffix("/chat/completions")
    parsed = urlparse(url)
    host = parsed.hostname or ""
    if not host or not (parsed.scheme == "https" or (parsed.scheme == "http" and is_private_host(host))):
        raise ValueError("AI_URL moet met https:// beginnen (http mag alleen binnen het eigen netwerk)")
    return url


def load_assistant(env: Mapping[str, str]) -> AssistantSettings | None:
    url = env.get("AI_URL", "").strip()
    if not url:
        return None
    model = env.get("AI_MODEL", "").strip()
    if not model:
        raise ValueError("AI_MODEL is required when AI_URL is set")
    return AssistantSettings(clean_ai_url(url), model, env.get("AI_KEY", "").strip())
