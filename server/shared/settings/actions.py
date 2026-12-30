"""The settings for carrying out proposals, from the environment."""
import re
from dataclasses import dataclass, fields
from typing import Mapping

from shared.action_limits import HIGHEST, ActionLimits
from shared.settings.env_file import require

HIGHEST_VLAN = 4094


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
    # For a school: a script may be marked as an exercise with intentional errors.
    exercises: bool = False
    # Which location the token belongs to, when the monitor cannot tell from the server names.
    site_id: str | None = None
    # Where a backup that is asked for goes. Empty means none can be asked for.
    backup_storage: str = ""
    # Where the cloud images for new VMs are.
    image_storage: str = "local"
    # A cloud-init file of the administrator that installs the guest agent. Empty: no scripts in new VMs.
    vm_snippet: str = ""
    # Where a VM fetches the answers for its installer, such as http://192.168.0.10:8099. Empty: off.
    install_url: str = ""
    # A model with vision that may install a VM by looking at its screen. Empty: off.
    screen_model: str = ""
    # The VLANs that may be chosen for a machine, 0 for none. Empty means none can be changed.
    vlans: frozenset[int] = frozenset()
    # How much one proposal may ask for. None when .env says nothing: the settings page does then.
    limits: ActionLimits | None = None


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


def _load_install_url(env: Mapping[str, str]) -> str:
    """Typed into the boot menu key by key, so only what can be typed; plain http with its own port."""
    url = env.get("INSTALL_URL", "").strip().rstrip("/")
    if url and not re.fullmatch(r"http://[a-z0-9.\-]+:\d{2,5}", url):
        raise ValueError("INSTALL_URL must look like http://192.168.0.10:8099")
    return url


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
        exercises=env.get("ACTIONS_EXERCISES", "").strip().lower() == "on",
        site_id=env.get("ACTIONS_SITE_ID", "").strip() or None,
        backup_storage=env.get("ACTIONS_BACKUP_STORAGE", "").strip(),
        image_storage=env.get("ACTIONS_IMAGE_STORAGE", "").strip() or "local",
        vm_snippet=env.get("ACTIONS_VM_SNIPPET", "").strip(),
        install_url=_load_install_url(env),
        screen_model=env.get("ACTIONS_SCREEN_MODEL", "").strip(),
        vlans=_load_vlans(env),
        limits=_load_limits(env),
    )
