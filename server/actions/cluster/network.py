"""What to warn about before a machine is put on a VLAN."""

from actions.cluster.proxmox_writer import ProxmoxWriter


async def bridge_warnings(writer: ProxmoxWriter, node: str, bridge: str, vlan: int | None) -> list[str]:
    """Silent when the token may not look at the network of the server."""
    if vlan and await writer.is_vlan_aware(node, bridge) is False:
        return [f"Brug {bridge} op {node} staat niet op 'VLAN aware'."]
    return []
