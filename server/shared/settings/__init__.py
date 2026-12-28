"""Settings from the environment and server/.env, one file per subject."""

from shared.settings.actions import HIGHEST_VLAN, ActionSettings, load_actions
from shared.settings.app import SOURCE_DEMO, SOURCE_NONE, SOURCE_PROXMOX, Settings, load_settings
from shared.settings.assistant import AssistantSettings, clean_ai_url
from shared.settings.env_file import read_env_file, require
from shared.settings.login import OidcSettings
from shared.settings.private_hosts import is_private_host
from shared.settings.proxmox import DEFAULT_ALWAYS_ON_TAG, ProxmoxSettings, load_proxmox
from shared.settings.review import ReviewSettings

__all__ = [
    "DEFAULT_ALWAYS_ON_TAG", "HIGHEST_VLAN", "SOURCE_DEMO", "SOURCE_NONE", "SOURCE_PROXMOX", "ActionSettings",
    "AssistantSettings", "OidcSettings", "ProxmoxSettings", "ReviewSettings", "Settings",
    "clean_ai_url", "is_private_host", "load_actions",
    "load_proxmox", "load_settings", "read_env_file", "require",
]
