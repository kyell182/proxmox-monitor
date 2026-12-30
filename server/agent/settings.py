"""The settings of the agent, from its environment."""
from dataclasses import dataclass
from typing import Mapping
from urllib.parse import urlparse

from agent.actions.allowed import EXTRA
from shared.settings import ActionSettings, ProxmoxSettings, load_actions, load_proxmox, require

DEFAULT_INTERVAL_SECONDS = 5.0
DEFAULT_HISTORY_SECONDS = 300.0
LOCAL_NAMES = ("localhost", "127.0.0.1", "::1")


@dataclass(frozen=True)
class AgentSettings:
    proxmox: ProxmoxSettings
    monitor_url: str
    token: str
    monitor_ca_file: str | None
    interval_seconds: float
    history_seconds: float
    # Only with a token for it: then this agent also carries out what is approved on the monitor.
    actions: ActionSettings | None = None
    # The parts beyond the small changes that this location turned on, by their name in agent.env.
    switched_on: frozenset[str] = frozenset()
    # Where the agent keeps what must survive a restart. Empty: nothing does.
    data_dir: str = ""


def _is_local(host: str) -> bool:
    return host in LOCAL_NAMES or host.endswith(".localhost")


def _monitor_url(env: Mapping[str, str]) -> str:
    """The token travels in every request, so plain http is only accepted on this very machine."""
    url = require(env, "MONITOR_URL").rstrip("/")
    parsed = urlparse(url)
    if parsed.scheme == "https" or (parsed.scheme == "http" and _is_local(parsed.hostname or "")):
        return url
    raise ValueError("MONITOR_URL must start with https:// (http is only allowed for localhost)")


def _switched_on(env: Mapping[str, str]) -> frozenset[str]:
    return frozenset(name for name in EXTRA if env.get(name, "").strip().lower() == "on")


def load_agent_settings(env: Mapping[str, str]) -> AgentSettings:
    return AgentSettings(
        proxmox=load_proxmox(env),
        monitor_url=_monitor_url(env),
        token=require(env, "AGENT_TOKEN"),
        monitor_ca_file=env.get("MONITOR_CA_FILE", "").strip() or None,
        interval_seconds=float(env.get("AGENT_INTERVAL_SECONDS", DEFAULT_INTERVAL_SECONDS)),
        history_seconds=float(env.get("AGENT_HISTORY_SECONDS", DEFAULT_HISTORY_SECONDS)),
        actions=load_actions(env),
        switched_on=_switched_on(env),
        data_dir=env.get("AGENT_DATA_DIR", "").strip(),
    )
