"""What every kind of proposal shares. Pure: no network, no database."""

from shared.action_limits import ActionLimits

BYTES_PER_MB = 1024 * 1024


class Refusal(Exception):
    """Why something cannot be proposed or done, in words for the user."""


def check_size(allowed: ActionLimits, memory_mb: int | None = None, cores: int | None = None, disk_gb: int | None = None) -> None:
    """One machine within what the administrator set."""
    wanted = [("geheugen", memory_mb, allowed.memory_gb * 1024, "MB"), ("processors", cores, allowed.cores, "processors"),
              ("schijf", disk_gb, allowed.disk_gb, "GB")]
    for what, value, highest, unit in wanted:
        if value and value > highest:
            raise Refusal(f"Te veel {what} per machine: hoogstens {highest} {unit}. Een beheerder stelt dit in onder "
                          "Instellingen → AI.")


def numbered_names(name: str, count: int, resources: list[dict]) -> list[str]:
    """One machine is called as typed; more get a number behind the name."""
    names = [name] if count == 1 else [f"{name}-{number:02d}" for number in range(1, count + 1)]
    if clash := sorted({item.get("name") for item in resources}.intersection(names)):
        raise Refusal(f"Deze namen bestaan al: {', '.join(clash)}. Kies een andere naam.")
    return names


def memory_warnings(resources: list[dict], node_name: str, needed_mb: int) -> list[str]:
    node = next((item for item in resources if item.get("type") == "node" and item.get("node") == node_name), {})
    if "maxmem" not in node or "mem" not in node:
        return ["Vrij geheugen van de server is niet te zien met dit token."]
    free = (node["maxmem"] - node["mem"]) // BYTES_PER_MB
    return [f"Samen {needed_mb} MB geheugen, er is nu {free} MB vrij."] if needed_mb > free else []
