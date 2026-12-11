from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

SOURCE_DEMO = "demo"
SOURCE_PROXMOX = "proxmox"
DEFAULT_REFRESH_SECONDS = 10.0
DEFAULT_ALWAYS_ON_TAG = "always-on"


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
class Settings:
    source: str
    refresh_seconds: float
    proxmox: ProxmoxSettings | None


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


def load_settings(env: Mapping[str, str]) -> Settings:
    source = env.get("SOURCE", SOURCE_DEMO).strip().lower()
    if source not in (SOURCE_DEMO, SOURCE_PROXMOX):
        raise ValueError(f"SOURCE must be '{SOURCE_DEMO}' or '{SOURCE_PROXMOX}', not '{source}'")
    refresh = float(env.get("REFRESH_SECONDS", DEFAULT_REFRESH_SECONDS))
    proxmox = _load_proxmox(env) if source == SOURCE_PROXMOX else None
    return Settings(source=source, refresh_seconds=refresh, proxmox=proxmox)
