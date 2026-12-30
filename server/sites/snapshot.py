"""The state that everything reads: pages, screens and alerts see the same."""
import asyncio
import logging
import time
from contextlib import contextmanager
from typing import Callable, Iterator

from sites.model import Site
from sites.source import SiteSource

logger = logging.getLogger(__name__)


class SiteSnapshot:
    """The latest known state. When a refresh fails the old figures stay, marked as silent."""

    def __init__(
        self, source: SiteSource, clock: Callable[[], float] = time.monotonic,
        annotate: Callable[[Site], Site] = lambda site: site,
    ) -> None:
        self._source = source
        # Adds what follows from the figures, such as the points of attention.
        self._annotate = annotate
        self._clock = clock
        self._sites: list[Site] = []
        self._silent_since: float | None = None
        self._listeners: set[asyncio.Queue[list[Site]]] = set()

    async def refresh(self) -> None:
        try:
            self._sites = await self._source.fetch()
            self._silent_since = None
        except Exception:
            logger.exception("Refreshing the sites failed; keeping the old figures")
            self._mark_silent()
        self._announce()

    @contextmanager
    def subscribe(self) -> Iterator[asyncio.Queue[list[Site]]]:
        """A queue that receives the sites after every refresh. It keeps only the newest."""
        queue: asyncio.Queue[list[Site]] = asyncio.Queue(maxsize=1)
        self._listeners.add(queue)
        try:
            yield queue
        finally:
            self._listeners.discard(queue)

    def _announce(self) -> None:
        for queue in self._listeners:
            if queue.full():
                queue.get_nowait()
            queue.put_nowait(self.sites())

    def sites(self) -> list[Site]:
        return [self._annotate(site) for site in self._measured()]

    def _measured(self) -> list[Site]:
        if self._silent_since is None:
            return self._sites
        elapsed = int(self._clock() - self._silent_since)
        return [site.model_copy(update={"seconds_since_report": site.seconds_since_report + elapsed}) for site in self._sites]

    def _mark_silent(self) -> None:
        if self._silent_since is not None:
            return
        self._silent_since = self._clock()
        self._sites = [site.model_copy(update={"agent_online": False}) for site in self._sites]
