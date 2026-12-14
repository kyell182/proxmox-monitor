"""The date and time for a model, which does not know them itself: of the person asking and of every location.
The browser says how far its own clock is from UTC, and Proxmox does that for a location."""

from datetime import datetime, timedelta, timezone

from sites.model import Site

DAYS = ("maandag", "dinsdag", "woensdag", "donderdag", "vrijdag", "zaterdag", "zondag")
NAME = "klok"
DEFINITION = {"type": "function", "function": {
    "name": NAME, "description": "De datum, de weekdag en het uur van dit moment: bij de gebruiker en op elke locatie. "
    "Neem de uren zoals ze er staan en reken niet zelf met tijdzones.",
    "parameters": {"type": "object", "properties": {}, "additionalProperties": False}}}


def read_clock(offset_minutes: int, now: datetime | None = None) -> dict:
    own = (now or datetime.now(timezone.utc)).astimezone(timezone(timedelta(minutes=offset_minutes)))
    return {"datum": f"{own:%Y-%m-%d}", "dag": DAYS[own.weekday()], "uur": f"{own:%H:%M}", "tijdzone": f"UTC{own:%:z}"}


def _location(site: Site, now: datetime | None) -> dict:
    if site.utc_offset_minutes is None:
        return {"locatie": site.name, "uur": "onbekend"}
    own = read_clock(site.utc_offset_minutes, now)
    return {"locatie": site.name, **own, "tijdzone": f"{site.time_zone or 'onbekend'} ({own['tijdzone']})"}


def location_clocks(sites: list[Site], now: datetime | None = None) -> list[dict]:
    return [_location(site, now) for site in sites]
