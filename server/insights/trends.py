"""How things went over time, for an AI. Reads the same history as the graphs."""

import asyncio
from typing import Awaitable, Callable

from history.source import HistorySource
from insights.figures import figures, storage_forecast
from mcp_endpoint.summaries import select_sites

PERIODS = {"uur": "hour", "dag": "day", "week": "week", "maand": "month", "jaar": "year"}
RANKED = {"processor": ("processorProcent",), "geheugen": ("geheugenProcent",), "verkeer": ("downloadMbit", "uploadMbit")}
LINES_PER_REQUEST = 8
MAX_MACHINES = 40
# An agent reports every five seconds and sends the lines of single machines only once they are asked for.
AGENT_WAIT_SECONDS = 8.0
TOP = 10
NOT_YET = "Nog geen cijfers. Bij een locatie met een agent komen ze pas na enkele seconden: vraag het dan nog eens."


class InsightRefused(Exception):
    """Why the question cannot be answered, in words for the AI."""


def _one_site(sites: list[dict], location: str | None) -> dict:
    found = select_sites(sites, location)
    if len(found) != 1:
        known = ", ".join(site["name"] for site in found) or "geen"
        raise InsightRefused(f"Noem één locatie: {known}.")
    return found[0]


def _subjects(site: dict, names: list[str]) -> dict[str, str]:
    """History subject -> name, for the asked machines and servers."""
    known = {guest["name"].lower(): (guest["id"], guest["name"]) for guest in site["guests"]}
    known |= {node["name"].lower(): (f"node/{node['name']}", node["name"]) for node in site["nodes"]}
    if missing := [name for name in names if name.strip().lower() not in known]:
        raise InsightRefused(f"Onbekend: {', '.join(missing)}. Bekend: {', '.join(name for _, name in known.values())}.")
    return dict(known[name.strip().lower()] for name in names)


def _timeframe(period: str) -> str:
    if period not in PERIODS:
        raise InsightRefused(f"Periode is {', '.join(PERIODS)}.")
    return PERIODS[period]


class Trends:
    def __init__(self, history: HistorySource, pause: Callable[[float], Awaitable[None]] = asyncio.sleep) -> None:
        self._history = history
        self._pause = pause

    async def course(self, sites: list[dict], location: str | None = None, period: str = "dag",
                     names: list[str] | None = None) -> dict:
        """The whole location, or only the named machines and servers."""
        site, timeframe = _one_site(sites, location), _timeframe(period)
        answer = {"location": site["name"], "periode": period}
        if names:
            subjects = _subjects(site, names[:MAX_MACHINES])
            return {**answer, "onderdelen": await self._per_subject(site, timeframe, subjects) or NOT_YET}
        points = await self._history.history(site["id"], timeframe)
        if not points:
            return {**answer, "opmerking": NOT_YET}
        forecast = storage_forecast(points)
        return {**answer, **figures(points), **({"voorspelling": forecast} if forecast else {})}

    async def ranking(self, sites: list[dict], location: str | None = None, period: str = "dag",
                      by: str = "processor") -> dict:
        """The machines that used the most on average, the busiest first."""
        if by not in RANKED:
            raise InsightRefused(f"Rangschikken kan op {', '.join(RANKED)}.")
        site, timeframe = _one_site(sites, location), _timeframe(period)
        running = [guest for guest in site["guests"] if guest["status"] == "running"][:MAX_MACHINES]
        rows = await self._per_subject(site, timeframe, {guest["id"]: guest["name"] for guest in running})
        ranked = sorted(rows, key=lambda row: sum(row.get(key, {}).get("gemiddeld", 0) for key in RANKED[by]), reverse=True)
        return {"location": site["name"], "periode": period, "op": by, "drukste": ranked[:TOP] or NOT_YET}

    async def _per_subject(self, site: dict, timeframe: str, subjects: dict[str, str]) -> list[dict]:
        ids = list(subjects)
        lines = await self._lines(site["id"], timeframe, ids)
        if len(lines) < len(ids):
            await self._pause(AGENT_WAIT_SECONDS)
            lines = await self._lines(site["id"], timeframe, ids)
        return [{"naam": subjects[subject], **figures(points)} for subject, points in lines.items() if points]

    async def _lines(self, site_id: str, timeframe: str, ids: list[str]) -> dict:
        found: dict = {}
        for start in range(0, len(ids), LINES_PER_REQUEST):
            found |= await self._history.lines(site_id, timeframe, ids[start:start + LINES_PER_REQUEST]) or {}
        return found
