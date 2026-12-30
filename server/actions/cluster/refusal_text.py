"""Says in plain words why Proxmox refused, and what to do about it. Pure."""

import re

PERMISSION = re.compile(r"Permission check failed \((?P<where>[^,]+), (?P<right>[^)]+)\)")


def refusal_text(status: int, reason: str) -> str:
    missing = PERMISSION.search(reason)
    if missing:
        return (f"Proxmox weigerde: de monitor mist het recht {missing['right']} op {missing['where']}. "
                f"Een beheerder geeft dat recht in Proxmox; zie docs/proxmox-rechten.md (HTTP {status}).")
    if status == 401:
        return ("Proxmox weigerde de sleutel van de monitor (HTTP 401). Kijk of het token in ACTIONS_TOKEN_* "
                "klopt en nog bestaat.")
    return f"Proxmox weigerde (HTTP {status} {reason})."
