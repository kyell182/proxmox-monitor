"""An account for every new machine, such as one per student. The monitor makes the passwords; they are shown
once to the person who approves and are kept nowhere."""

import re
import secrets
import unicodedata
from dataclasses import dataclass

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.proposal.answers import Answers
from actions.proposal.model import Result
from actions.rules.planning import Refusal

NUMBERED = "student"
PASSWORD_LENGTH = 12
# Without characters that look alike on paper.
ALPHABET = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
LONGEST_NAME = 32


@dataclass(frozen=True)
class Account:
    machine: str
    username: str
    password: str

    def answers(self, typed: Answers) -> Answers:
        return typed.model_copy(update={"username": self.username, "password": self.password})


def linux_username(name: str) -> str:
    """'Zoë Van den Berg' becomes 'zoe-van-den-berg'."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    username = re.sub(r"[^a-z0-9_-]+", "-", plain).strip("-")
    if username[:1].isdigit():
        username = f"s{username}"
    if not username or username == "root":
        raise Refusal(f"'{name}' kan geen gebruikersnaam worden.")
    return username[:LONGEST_NAME]


def _unique(usernames: list[str]) -> list[str]:
    taken: list[str] = []
    for username in usernames:
        found, number = username, 1
        while found in taken:
            number += 1
            found = f"{username[:LONGEST_NAME - 4]}-{number}"
        taken.append(found)
    return taken


def make_accounts(machines: list[str], names: list[str]) -> list[Account]:
    typed = [name for name in names if name.strip()]
    if typed and len(typed) != len(machines):
        raise Refusal(f"Geef {len(machines)} namen, één per machine, of laat het veld leeg. Nu zijn het er {len(typed)}.")
    usernames = _unique([linux_username(name) for name in typed]
                        or [f"{NUMBERED}{number:02d}" for number in range(1, len(machines) + 1)])
    return [Account(machine, username, "".join(secrets.choice(ALPHABET) for _ in range(PASSWORD_LENGTH)))
            for machine, username in zip(machines, usernames)]


async def _address(action, writer: ProxmoxWriter, vmid: int) -> str:
    """Empty when it cannot be told, which is no reason to call the machine failed."""
    try:
        if action.kind == "container" and action.start:
            return await writer.address(action.node, vmid)
        # Only the guest agent tells it, which the snippet installs.
        if action.kind == "vm" and action.start and action.snippet:
            return await writer.vm_address(action.node, vmid)
    except RuntimeError:
        pass
    return ""


async def personal_result(result: Result, account: Account, action, writer: ProxmoxWriter) -> Result:
    """The result without the username, which can be the name of a student and is nothing for an AI."""
    message = result.message.replace(f"Gebruiker {account.username} aangemaakt", "Eigen account aangemaakt")
    address = result.address or (await _address(action, writer, result.vmid) if result.ok else "")
    return result.model_copy(update={"message": message, "address": address})
