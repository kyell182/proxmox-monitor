"""All settings of the monitor, read once at the start."""
from dataclasses import dataclass
from typing import Mapping

from shared.settings.actions import ActionSettings, load_actions
from shared.settings.assistant import AssistantSettings, load_assistant
from shared.settings.login import OidcSettings, load_oidc
from shared.settings.proxmox import ProxmoxSettings, load_proxmox
from shared.settings.review import ReviewSettings, load_review

SOURCE_DEMO = "demo"
SOURCE_PROXMOX = "proxmox"
SOURCE_NONE = "none"
SOURCES = (SOURCE_DEMO, SOURCE_PROXMOX, SOURCE_NONE)
DEFAULT_REFRESH_SECONDS = 5.0
DEFAULT_DATA_DIR = "data"
DEFAULT_KEY_FILE = "keys/secret.key"
MIN_READ_KEY_LENGTH = 32


@dataclass(frozen=True)
class Settings:
    source: str
    refresh_seconds: float
    proxmox: ProxmoxSettings | None
    oidc: OidcSettings | None
    # Where the settings made in the browser are kept. Without it there is no settings page and no agents.
    data_dir: str | None = None
    key_file: str = DEFAULT_KEY_FILE
    # Lets a program without a browser read the sites. Without it only a login does.
    read_key: str | None = None
    # The AI model behind the Assistant button. Without it there is no button.
    assistant: AssistantSettings | None = None
    # What an AI may propose and a person approve. Without it nothing in Proxmox can ever be changed.
    actions: ActionSettings | None = None
    # The second AI that reviews proposals, as far as server/.env says.
    review: ReviewSettings = ReviewSettings()


def _load_read_key(env: Mapping[str, str]) -> str | None:
    key = env.get("READ_KEY", "").strip()
    if key and len(key) < MIN_READ_KEY_LENGTH:
        raise ValueError(f"READ_KEY must be at least {MIN_READ_KEY_LENGTH} characters")
    return key or None


def load_settings(env: Mapping[str, str]) -> Settings:
    source = env.get("SOURCE", SOURCE_DEMO).strip().lower()
    if source not in SOURCES:
        raise ValueError(f"SOURCE must be one of {', '.join(SOURCES)}, not '{source}'")
    refresh = float(env.get("REFRESH_SECONDS", DEFAULT_REFRESH_SECONDS))
    proxmox = load_proxmox(env) if source == SOURCE_PROXMOX else None
    return Settings(
        source=source,
        refresh_seconds=refresh,
        proxmox=proxmox,
        oidc=load_oidc(env),
        data_dir=env.get("DATA_DIR", "").strip() or DEFAULT_DATA_DIR,
        key_file=env.get("ENCRYPTION_KEY_FILE", "").strip() or DEFAULT_KEY_FILE,
        read_key=_load_read_key(env),
        assistant=load_assistant(env),
        actions=load_actions(env),
        review=load_review(env),
    )
