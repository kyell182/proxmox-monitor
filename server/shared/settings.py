from dataclasses import dataclass, fields
from ipaddress import ip_address
from pathlib import Path
from typing import Mapping

from shared.action_limits import HIGHEST, ActionLimits
from urllib.parse import urlparse

SOURCE_DEMO = "demo"
SOURCE_PROXMOX = "proxmox"
SOURCE_NONE = "none"
SOURCES = (SOURCE_DEMO, SOURCE_PROXMOX, SOURCE_NONE)
DEFAULT_REFRESH_SECONDS = 5.0
DEFAULT_DATA_DIR = "data"
DEFAULT_KEY_FILE = "keys/secret.key"
DEFAULT_ALWAYS_ON_TAG = "always-on"
HIGHEST_VLAN = 4094
DEFAULT_ADMIN_GROUP = "monitor-admin"
DEFAULT_VIEWER_GROUP = "monitor-viewer"
MIN_SESSION_SECRET_LENGTH = 32
MIN_READ_KEY_LENGTH = 32


@dataclass(frozen=True)
class ProxmoxSettings:
    url: str
    token_id: str
    token_secret: str
    site_id: str
    site_name: str
    ca_file: str | None
    always_on_tag: str
    # Other nodes of the same cluster, tried when the first address does not answer.
    fallback_urls: tuple[str, ...] = ()
    # The CA certificate itself, for a connection made in the browser.
    ca_pem: str | None = None


@dataclass(frozen=True)
class OidcSettings:
    issuer: str
    client_id: str
    client_secret: str
    admin_group: str
    viewer_group: str
    public_url: str
    session_secret: str


@dataclass(frozen=True)
class AssistantSettings:
    # An OpenAI-compatible API, for example `https://ai.school.example/v1`.
    url: str
    model: str
    key: str = ""


@dataclass(frozen=True)
class ActionSettings:
    """A second token, which may change things, but only inside one pool."""

    url: str
    token_id: str
    token_secret: str
    pool: str
    # Where new containers go; an AI cannot choose these.
    storage: str
    template_storage: str
    bridge: str
    ca_file: str | None = None
    # Turning off a machine with this tag asks to type its name.
    always_on_tag: str = "always-on"
    # Whether an AI may propose scripts that run inside new containers.
    scripts: bool = False
    # Which location the token belongs to, when the monitor cannot tell from the server names.
    site_id: str | None = None
    # Where a backup that is asked for goes. Empty means none can be asked for.
    backup_storage: str = ""
    # The VLANs that may be chosen for a machine, 0 for none. Empty means none can be changed.
    vlans: frozenset[int] = frozenset()
    # How much one proposal may ask for. None when .env says nothing: the settings page does then.
    limits: ActionLimits | None = None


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


def read_env_file(path: Path) -> dict[str, str]:
    """Reads KEY=VALUE lines; a missing file is fine, the real environment can hold everything."""
    if not path.is_file():
        return {}
    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def require(env: Mapping[str, str], key: str) -> str:
    value = env.get(key, "").strip()
    if not value:
        raise ValueError(f"{key} is required")
    return value


def load_proxmox(env: Mapping[str, str]) -> ProxmoxSettings:
    urls = [url.strip().rstrip("/") for url in require(env, "PROXMOX_URL").split(",") if url.strip()]
    return ProxmoxSettings(
        url=urls[0],
        fallback_urls=tuple(urls[1:]),
        token_id=require(env, "PROXMOX_TOKEN_ID"),
        token_secret=require(env, "PROXMOX_TOKEN_SECRET"),
        site_id=env.get("PROXMOX_SITE_ID", "proxmox").strip() or "proxmox",
        site_name=env.get("PROXMOX_SITE_NAME", "Proxmox").strip() or "Proxmox",
        ca_file=env.get("PROXMOX_CA_FILE", "").strip() or None,
        always_on_tag=env.get("PROXMOX_ALWAYS_ON_TAG", DEFAULT_ALWAYS_ON_TAG).strip(),
    )


def _require_for_login(env: Mapping[str, str], key: str) -> str:
    value = env.get(key, "").strip()
    if not value:
        raise ValueError(f"{key} is required when OIDC_ISSUER is set")
    return value


def _load_oidc(env: Mapping[str, str]) -> OidcSettings | None:
    """Login is off when no issuer is given, which is only meant for local testing."""
    issuer = env.get("OIDC_ISSUER", "").strip()
    if not issuer:
        return None
    session_secret = _require_for_login(env, "SESSION_SECRET")
    if len(session_secret) < MIN_SESSION_SECRET_LENGTH:
        raise ValueError(f"SESSION_SECRET must be at least {MIN_SESSION_SECRET_LENGTH} characters")
    return OidcSettings(
        issuer=issuer if issuer.endswith("/") else issuer + "/",
        client_id=_require_for_login(env, "OIDC_CLIENT_ID"),
        client_secret=_require_for_login(env, "OIDC_CLIENT_SECRET"),
        admin_group=env.get("OIDC_ADMIN_GROUP", DEFAULT_ADMIN_GROUP).strip(),
        viewer_group=env.get("OIDC_VIEWER_GROUP", DEFAULT_VIEWER_GROUP).strip(),
        public_url=_require_for_login(env, "PUBLIC_URL").rstrip("/"),
        session_secret=session_secret,
    )


def _load_read_key(env: Mapping[str, str]) -> str | None:
    key = env.get("READ_KEY", "").strip()
    if key and len(key) < MIN_READ_KEY_LENGTH:
        raise ValueError(f"READ_KEY must be at least {MIN_READ_KEY_LENGTH} characters")
    return key or None


def is_private_host(host: str) -> bool:
    if host == "localhost" or host.endswith(".localhost"):
        return True
    try:
        return ip_address(host).is_private
    except ValueError:
        return False


def clean_ai_url(address: str) -> str:
    # Documentation of a gateway often shows the full address of one call; only the start is needed.
    url = address.strip().rstrip("/").removesuffix("/chat/completions")
    parsed = urlparse(url)
    host = parsed.hostname or ""
    if not host or not (parsed.scheme == "https" or (parsed.scheme == "http" and is_private_host(host))):
        raise ValueError("AI_URL moet met https:// beginnen (http mag alleen binnen het eigen netwerk)")
    return url


def _load_assistant(env: Mapping[str, str]) -> AssistantSettings | None:
    url = env.get("AI_URL", "").strip()
    if not url:
        return None
    model = env.get("AI_MODEL", "").strip()
    if not model:
        raise ValueError("AI_MODEL is required when AI_URL is set")
    return AssistantSettings(clean_ai_url(url), model, env.get("AI_KEY", "").strip())


def _load_vlans(env: Mapping[str, str]) -> frozenset[int]:
    """The VLANs an AI may choose; 0 stands for none. Empty leaves changing VLANs off."""
    words = [word.strip() for word in env.get("ACTIONS_VLANS", "").split(",") if word.strip()]
    if not all(word.isdigit() and int(word) <= HIGHEST_VLAN for word in words):
        raise ValueError(f"ACTIONS_VLANS must be numbers from 0 to {HIGHEST_VLAN}, separated by commas")
    return frozenset(int(word) for word in words)


def _load_limits(env: Mapping[str, str]) -> ActionLimits | None:
    """ACTIONS_MAX_MACHINES and the others; what is left out keeps its default."""
    given = {}
    for field in fields(ActionLimits):
        key = f"ACTIONS_MAX_{field.name.upper()}"
        word = env.get(key, "").strip()
        if not word:
            continue
        highest = getattr(HIGHEST, field.name)
        if not (word.isdigit() and 1 <= int(word) <= highest):
            raise ValueError(f"{key} must be a number from 1 to {highest}")
        given[field.name] = int(word)
    return ActionLimits(**given) if given else None


def load_actions(env: Mapping[str, str]) -> ActionSettings | None:
    token_id = env.get("ACTIONS_TOKEN_ID", "").strip()
    if not token_id:
        return None
    url = env.get("ACTIONS_PROXMOX_URL", "").strip() or env.get("PROXMOX_URL", "").split(",")[0].strip()
    if not url.startswith("https://"):
        raise ValueError("ACTIONS_PROXMOX_URL (or PROXMOX_URL) must start with https://")
    return ActionSettings(
        url=url.rstrip("/"),
        token_id=token_id,
        token_secret=require(env, "ACTIONS_TOKEN_SECRET"),
        pool=env.get("ACTIONS_POOL", "").strip() or "ai",
        storage=env.get("ACTIONS_STORAGE", "").strip() or "local-lvm",
        template_storage=env.get("ACTIONS_TEMPLATE_STORAGE", "").strip() or "local",
        bridge=env.get("ACTIONS_BRIDGE", "").strip() or "vmbr0",
        ca_file=env.get("ACTIONS_CA_FILE", "").strip() or env.get("PROXMOX_CA_FILE", "").strip() or None,
        always_on_tag=env.get("PROXMOX_ALWAYS_ON_TAG", "").strip() or "always-on",
        scripts=env.get("ACTIONS_SCRIPTS", "").strip().lower() == "on",
        site_id=env.get("ACTIONS_SITE_ID", "").strip() or None,
        backup_storage=env.get("ACTIONS_BACKUP_STORAGE", "").strip(),
        vlans=_load_vlans(env),
        limits=_load_limits(env),
    )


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
        oidc=_load_oidc(env),
        data_dir=env.get("DATA_DIR", "").strip() or DEFAULT_DATA_DIR,
        key_file=env.get("ENCRYPTION_KEY_FILE", "").strip() or DEFAULT_KEY_FILE,
        read_key=_load_read_key(env),
        assistant=_load_assistant(env),
        actions=load_actions(env),
    )
