"""What this agent does for the monitor. A few small changes come with the actions token; everything more is
off until the location itself turns it on in agent.env."""

BASIC = frozenset({"machines", "snapshots", "propose_power", "propose_change", "propose_snapshot", "propose_backup",
                   "propose_rollback", "propose_vlan"})
# Per setting in agent.env what it adds.
EXTRA = {
    "ACTIONS_MANAGE": frozenset({"propose_disk", "propose_tags", "propose_delete"}),
    "ACTIONS_SCRIPTS": frozenset({"propose_script"}),
    "ACTIONS_CREATE": frozenset({"templates", "propose_copies", "propose_containers", "propose_vms", "options", "order"}),
}


def allowed_methods(switched_on: set[str]) -> frozenset[str]:
    return BASIC.union(*(EXTRA[name] for name in switched_on if name in EXTRA))


def turned_off(method: str) -> str:
    """Why a method is refused, and who can change that."""
    setting = next((name for name, methods in EXTRA.items() if method in methods), None)
    if not setting:
        return "Dit doet de agent op deze locatie niet."
    return f"Dit staat op deze locatie uit: een beheerder zet het aan met {setting}=on in agent.env."
