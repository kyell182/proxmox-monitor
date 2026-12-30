"""Pushes the state to open pages."""
import asyncio
from typing import AsyncIterator, Awaitable, Callable

from pydantic import TypeAdapter

from sites.model import Site
from sites.snapshot import SiteSnapshot

HEARTBEAT_SECONDS = 15.0
_SITES = TypeAdapter(list[Site])


def _event(sites: list[Site]) -> str:
    return f"data: {_SITES.dump_json(sites, by_alias=True).decode()}\n\n"


async def site_events(
    snapshot: SiteSnapshot,
    is_disconnected: Callable[[], Awaitable[bool]],
    heartbeat_seconds: float = HEARTBEAT_SECONDS,
) -> AsyncIterator[str]:
    """Server-Sent Events: the current sites at once, then after every refresh.

    The heartbeat keeps proxies such as Traefik from closing a connection that looks idle.
    """
    with snapshot.subscribe() as queue:
        yield _event(snapshot.sites())
        while not await is_disconnected():
            try:
                yield _event(await asyncio.wait_for(queue.get(), heartbeat_seconds))
            except asyncio.TimeoutError:
                yield ": heartbeat\n\n"
