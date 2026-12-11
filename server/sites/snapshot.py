import logging
import time
from typing import Callable

from sites.model import Site
from sites.source import SiteSource

logger = logging.getLogger(__name__)


class SiteSnapshot:
    """The latest known state. When a refresh fails the old figures stay, marked as silent."""

    def __init__(self, source: SiteSource, clock: Callable[[], float] = time.monotonic) -> None:
        self._source = source
        self._clock = clock
        self._sites: list[Site] = []
        self._silent_since: float | None = None

    async def refresh(self) -> None:
        try:
            self._sites = await self._source.fetch()
            self._silent_since = None
        except Exception:
            logger.exception("Refreshing the sites failed; keeping the old figures")
            self._mark_silent()

    def sites(self) -> list[Site]:
        if self._silent_since is None:
            return self._sites
        elapsed = int(self._clock() - self._silent_since)
        return [site.model_copy(update={"seconds_since_report": site.seconds_since_report + elapsed}) for site in self._sites]

    def _mark_silent(self) -> None:
        if self._silent_since is not None:
            return
        self._silent_since = self._clock()
        self._sites = [site.model_copy(update={"agent_online": False}) for site in self._sites]
