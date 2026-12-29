"""Waiting for a VM can take an hour. Meanwhile someone may remove it or switch it off; then there is nothing left
to wait for."""

import asyncio
from typing import Awaitable, TypeVar

from actions.cluster.proxmox_writer import ProxmoxWriter

LOOK_SECONDS = 5.0
# Half a minute: a restart or a short hiccup of Proxmox does not end an installation.
MISSES_ALLOWED = 6
GONE = "De VM is verwijderd of uitgezet terwijl de monitor erop wachtte."

Told = TypeVar("Told")


async def while_running(writer: ProxmoxWriter, node: str, vmid: int, waiting: Awaitable[Told]) -> Told:
    """What `waiting` gives, unless the VM is gone before that. Only looks, changes nothing."""
    task = asyncio.ensure_future(waiting)
    misses = 0
    try:
        while not (await asyncio.wait({task}, timeout=LOOK_SECONDS))[0]:
            misses = 0 if await writer.is_running(node, vmid) else misses + 1
            if misses >= MISSES_ALLOWED:
                raise RuntimeError(GONE)
        return task.result()
    finally:
        task.cancel()
