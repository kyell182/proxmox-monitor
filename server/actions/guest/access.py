"""Works inside a container: a user, a script. Proxmox cannot do this itself, so the monitor logs in over
SSH. For a new container with a key that only exists for that machine and is removed afterwards; for an
existing one with the key a person put there."""

import asyncio
import shlex
from typing import Callable

import asyncssh

from actions.guest.work import GuestWork

ATTEMPTS = 45
# A machine that already runs answers at once or not at all.
EXISTING_ATTEMPTS = 3
PAUSE_SECONDS = 2
CONNECT_TIMEOUT_SECONDS = 5
# A desktop on hard disks takes well over ten minutes.
SCRIPT_TIMEOUT_SECONDS = 1800
OUTPUT_KEPT = 4000
# The script goes into a file first: a command in it that reads input cannot swallow the lines after it.
RUN_SCRIPT = 'f=$(mktemp) && cat > "$f" && DEBIAN_FRONTEND=noninteractive bash -e "$f" </dev/null 2>&1; s=$?; rm -f "$f"; exit $s'


class GuestError(Exception):
    """What went wrong inside the machine, with what it printed. That output is for people, not for an AI."""

    def __init__(self, message: str, output: str = "") -> None:
        super().__init__(message)
        self.output = output


class GuestAccess:
    def new_key(self) -> asyncssh.SSHKey:
        return asyncssh.generate_private_key("ssh-ed25519")

    async def set_up(self, address: str, key: asyncssh.SSHKey, work: GuestWork) -> str:
        """Returns what the script printed."""
        async with await self._connect(address, key) as connection:
            try:
                if work.username:
                    await self._add_user(connection, work)
                return await self._run_script(connection, work.script) if work.script else ""
            finally:
                # Only the line of the monitor: a script may have put a key there on purpose.
                own = key.export_public_key().decode().split()[1]
                await connection.run(f"sed -i '\\|{own}|d' /root/.ssh/authorized_keys", check=True)

    async def run_in_new_vm(self, address: str, username: str, key: asyncssh.SSHKey, script: str) -> str:
        """A cloud image lets root not log in: the monitor comes in as the new user and uses sudo."""
        async with await self._connect(address, key, username=username) as connection:
            try:
                # Cloud-init may still be installing; two package managers at once fail.
                await connection.run("cloud-init status --wait", timeout=SCRIPT_TIMEOUT_SECONDS)
                return await self._run_script(connection, script, f"sudo bash -c {shlex.quote(RUN_SCRIPT)}")
            finally:
                own = key.export_public_key().decode().split()[1]
                await connection.run(f"sed -i '\\|{own}|d' ~/.ssh/authorized_keys", check=True)

    async def run_in(self, address: str, key: asyncssh.SSHKey, script: str, trusts: Callable[[str], bool]) -> str:
        """Runs a script in a machine that exists, but only when it is still the same machine that answers."""
        try:
            connection = await self._connect(address, key, EXISTING_ATTEMPTS)
        except (OSError, asyncssh.Error, TimeoutError) as error:
            raise GuestError(f"Inloggen in de container lukte niet: staat SSH aan en de sleutel erin? ({error})") from error
        async with connection:
            if not trusts(connection.get_server_host_key().get_fingerprint()):
                raise GuestError("De container antwoordt met een andere sleutel dan de vorige keer. Er is niets uitgevoerd.")
            return await self._run_script(connection, script)

    async def _add_user(self, connection: asyncssh.SSHClientConnection, work: GuestWork) -> None:
        await connection.run(f"useradd --create-home --shell /bin/bash {shlex.quote(work.username)}", check=True)
        # Over the input and not in the command, where other processes could read it.
        await connection.run("chpasswd", input=f"{work.username}:{work.password}\n", check=True)

    async def _run_script(self, connection: asyncssh.SSHClientConnection, script: str, command: str = RUN_SCRIPT) -> str:
        try:
            result = await connection.run(command, input=script, timeout=SCRIPT_TIMEOUT_SECONDS, errors="replace")
        except asyncssh.TimeoutError as error:
            raise GuestError("Het script duurde te lang.", str(error.stdout or "")[-OUTPUT_KEPT:]) from error
        output = str(result.stdout or "")[-OUTPUT_KEPT:]
        if result.exit_status != 0:
            raise GuestError(f"Het script stopte met een fout (code {result.exit_status}).", output)
        return output

    async def _connect(self, address: str, key: asyncssh.SSHKey, attempts: int = ATTEMPTS,
                       username: str = "root") -> asyncssh.SSHClientConnection:
        """A new machine needs a moment before it listens."""
        for attempt in range(attempts):
            try:
                # Its host key cannot be known yet: Proxmox does not tell it.
                return await asyncssh.connect(address, username=username, client_keys=[key], known_hosts=None,
                                              config=None, agent_path=None, connect_timeout=CONNECT_TIMEOUT_SECONDS)
            except (OSError, asyncssh.Error, TimeoutError):
                if attempt == attempts - 1:
                    raise
                await asyncio.sleep(PAUSE_SECONDS)
