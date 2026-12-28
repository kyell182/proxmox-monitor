"""The tag that shows a VLAN in Proxmox itself, such as `vlan10`. The monitor keeps it in step with the
network card; all other tags stay as they are. Pure."""

import re

VLAN_TAG = re.compile(r"vlan[-_]?\d+", re.IGNORECASE)


def vlan_tag(vlan: int | None) -> str:
    return f"vlan{vlan}" if vlan else ""


def new_vlan_tags(vlan: int | None) -> dict[str, str]:
    """What a new machine gets; nothing without a VLAN."""
    return {"tags": vlan_tag(vlan)} if vlan else {}


def with_vlan_tag(tags: str, vlan: int | None) -> str:
    """The tags of an existing machine after its VLAN changed. Empty when none are left."""
    kept = [tag for tag in re.split(r"[;, ]+", tags) if tag and not VLAN_TAG.fullmatch(tag)]
    return ";".join(kept + ([vlan_tag(vlan)] if vlan else []))
