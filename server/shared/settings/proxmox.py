"""How to reach the Proxmox that is read from the environment."""
from dataclasses import dataclass
from typing import Mapping

from shared.settings.env_file import require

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
    # Other nodes of the same cluster, tried when the first address does not answer.
    fallback_urls: tuple[str, ...] = ()
    # The CA certificate itself, for a connection made in the browser.
    ca_pem: str | None = None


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
