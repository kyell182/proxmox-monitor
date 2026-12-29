"""The line on the card about how long an installation takes. Always an estimate, and it says so."""

from actions.install.times import InstallTimes

ROW = "Geschatte duur"
SECONDS_PER_MINUTE = 60


def duration(machines: int, at_once: int, seconds: int | None = None) -> str:
    """`seconds` is what one machine took before; without it a fixed guess is given."""
    took = f"ongeveer {max(round(seconds / SECONDS_PER_MINUTE), 1)} min" if seconds else "ongeveer een kwartier"
    basis = "schatting uit vorige installaties op deze opslag" if seconds else "schatting, hangt af van je hardware"
    if machines == 1:
        return f"{took} ({basis})"
    together = min(machines, at_once)
    order = f"{together} tegelijk" if together > 1 else "na elkaar"
    return f"{took} per machine, {order} ({basis})"


def with_measured_duration(planned: dict, times: InstallTimes, at_once: int) -> dict:
    """For an installation that was done before; any other plan stays as it is."""
    action = planned["action"]
    if action.kind != "autoinstall":
        return planned
    seconds = times.typical(action.family.label, action.storage)
    line = duration(len(planned["names"]), at_once, seconds)
    changes = [(label, line if label == ROW else value) for label, value in planned["changes"]]
    return {**planned, "changes": changes}
