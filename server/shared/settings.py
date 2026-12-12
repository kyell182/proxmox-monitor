from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

SOURCE_DEMO = "demo"
SOURCE_PROXMOX = "proxmox"
DEFAULT_REFRESH_SECONDS = 5.0
DEFAULT_ALWAYS_ON_TAG = "always-on"
DEFAULT_ADMIN_GROUP = "monitor-admin"
DEFAULT_VIEWER_GROUP = "monitor-viewer"
MIN_SESSION_SECRET_LENGTH = 32
DEFAULT_HISTORY_DATABASE = "data/history.db"
DEFAULT_HISTORY_DAYS = 30


@dataclass(frozen=True)
class ProxmoxSettings:
    url: str
    token_id: str
    token_secret: str
    site_id: str
    site_name: str
    ca_file: str | None
    always_on_tag: str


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
class HistorySettings:
    database_path: str
    keep_days: int


@dataclass(frozen=True)
class Settings:
    source: str
    refresh_seconds: float
    proxmox: ProxmoxSettings | None
    oidc: OidcSettings | None
    history: HistorySettings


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


def _require(env: Mapping[str, str], key: str) -> str:
    value = env.get(key, "").strip()
    if not value:
        raise ValueError(f"{key} is required when SOURCE=proxmox")
    return value


def _load_proxmox(env: Mapping[str, str]) -> ProxmoxSettings:
    return ProxmoxSettings(
        url=_require(env, "PROXMOX_URL").rstrip("/"),
        token_id=_require(env, "PROXMOX_TOKEN_ID"),
        token_secret=_require(env, "PROXMOX_TOKEN_SECRET"),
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


def _load_history(env: Mapping[str, str]) -> HistorySettings:
    return HistorySettings(
        database_path=env.get("HISTORY_DB", DEFAULT_HISTORY_DATABASE).strip() or DEFAULT_HISTORY_DATABASE,
        keep_days=int(env.get("HISTORY_DAYS", DEFAULT_HISTORY_DAYS)),
    )


def load_settings(env: Mapping[str, str]) -> Settings:
    source = env.get("SOURCE", SOURCE_DEMO).strip().lower()
    if source not in (SOURCE_DEMO, SOURCE_PROXMOX):
        raise ValueError(f"SOURCE must be '{SOURCE_DEMO}' or '{SOURCE_PROXMOX}', not '{source}'")
    refresh = float(env.get("REFRESH_SECONDS", DEFAULT_REFRESH_SECONDS))
    proxmox = _load_proxmox(env) if source == SOURCE_PROXMOX else None
    return Settings(source=source, refresh_seconds=refresh, proxmox=proxmox, oidc=_load_oidc(env), history=_load_history(env))
