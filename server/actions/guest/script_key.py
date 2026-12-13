"""The key with which the monitor logs in to containers that a person opened for scripts. Unlike the key
for a new container it stays, so it is kept next to the encryption key and not in the database."""

import os
from pathlib import Path

import asyncssh

COMMENT = "proxmox-monitor"


class ScriptKey:
    def __init__(self, path: Path) -> None:
        self._path = path

    def private(self) -> asyncssh.SSHKey:
        if not self._path.is_file():
            self._create()
        return asyncssh.read_private_key(str(self._path))

    def public(self) -> str:
        """The line that goes into authorized_keys of a container."""
        kind, key = self.private().export_public_key().decode().split()[:2]
        return f"{kind} {key} {COMMENT}"

    def _create(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        content = asyncssh.generate_private_key("ssh-ed25519").export_private_key()
        with os.fdopen(os.open(self._path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as file:
            file.write(content)
