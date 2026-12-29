"""The checks every plan for new machines goes through."""

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.rules.balloon import check_minimum
from actions.rules.capacity import Demand, capacity_warnings, require_room
from actions.rules.planning import Refusal, check_size, numbered_names


def check_choices(writer: ProxmoxWriter, wish) -> None:
    """The sizes within the limits, and no other VLAN than an existing machine could be moved to."""
    check_size(writer.limits, wish.memory_mb, wish.cores, wish.disk_gb)
    # A container has no balloon, so its wish has no minimum.
    check_minimum(getattr(wish, "minimum_memory_mb", None), wish.memory_mb)
    if wish.vlan and wish.vlan not in writer.vlans:
        raise Refusal(f"VLAN {wish.vlan} is niet toegelaten. Een beheerder kiest de VLAN's onder Instellingen → AI.")


def names_that_fit(demand_of, wish, resources: list[dict]) -> tuple[list[str], list[str]]:
    """The names of the new machines and what to warn about. `demand_of`: how much that many of them ask."""
    names = numbered_names(wish.name, wish.count, resources)
    demand: Demand = demand_of(wish.count)
    require_room(resources, demand)
    return names, capacity_warnings(resources, demand)
