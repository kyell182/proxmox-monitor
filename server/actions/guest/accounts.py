"""Makes a user inside a container that was just created. Proxmox cannot do this itself, so the monitor
logs in once over SSH with a key that only exists for this one machine and removes it afterwards."""

import asyncio
import shlex

import asyncssh

ATTEMPTS = 45
PAUSE_SECONDS = 2
CONNECT_TIMEOUT_SECONDS = 5


class GuestAccounts:
    def new_key(self) -> asyncssh.SSHKey:
        return asyncssh.generate_private_key("ssh-ed25519")

    async def create(self, address: str, key: asyncssh.SSHKey, username: str, password: str) -> None:
        async with await self._connect(address, key) as connection:
            await connection.run(f"useradd --create-home --shell /bin/bash {shlex.quote(username)}", check=True)
            # Over the input and not in the command, where other processes could read it.
            await connection.run("chpasswd", input=f"{username}:{password}\n", check=True)
            await connection.run("rm -f /root/.ssh/authorized_keys", check=True)

    async def _connect(self, address: str, key: asyncssh.SSHKey) -> asyncssh.SSHClientConnection:
        """A new machine needs a moment before it listens."""
        for attempt in range(ATTEMPTS):
            try:
                # Its host key cannot be known yet: Proxmox does not tell it.
                return await asyncssh.connect(address, username="root", client_keys=[key], known_hosts=None,
                                              config=None, agent_path=None, connect_timeout=CONNECT_TIMEOUT_SECONDS)
            except (OSError, asyncssh.Error, TimeoutError):
                if attempt == ATTEMPTS - 1:
                    raise
                await asyncio.sleep(PAUSE_SECONDS)
