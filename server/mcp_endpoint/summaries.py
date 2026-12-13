"""Turns the sites of the monitor into short answers. Pure: no network, no files."""

from shared.settings import DEFAULT_ALWAYS_ON_TAG


class UnknownSite(Exception):
    pass


def select_sites(sites: list[dict], wanted: str | None) -> list[dict]:
    if not wanted:
        return sites
    name = wanted.strip().lower()
    found = [site for site in sites if name in (site["id"].lower(), site["name"].lower())]
    if not found:
        known = ", ".join(site["name"] for site in sites) or "geen"
        raise UnknownSite(f"Onbekende locatie '{wanted}'. Bekende locaties: {known}.")
    return found


def _header(site: dict) -> dict:
    """When a site is silent its figures are the last ones seen, which must not be hidden."""
    header = {"location": site["name"], "isReporting": site["agentOnline"]}
    if not site["agentOnline"]:
        header["secondsSinceReport"] = site["secondsSinceReport"]
    return header


def _overview(site: dict) -> dict:
    guests = site["guests"]
    return {
        **_header(site),
        "nodes": site["nodes"],
        "storage": site["storage"],
        "guestCount": len(guests),
        "runningCount": sum(guest["status"] == "running" for guest in guests),
        "problemCount": len(site["attention"]),
    }


def locations(sites: list[dict]) -> list[dict]:
    return [_overview(site) for site in sites]


def problems(sites: list[dict], location: str | None = None) -> list[dict]:
    keys = ("severity", "title", "advice")
    return [
        {**_header(site), "problems": [{key: item[key] for key in keys} for item in site["attention"]]}
        for site in select_sites(sites, location)
    ]


def _with_all_tags(guest: dict) -> dict:
    """The monitor keeps the always-on tag apart. An AI that does not see it says there are no tags."""
    if not guest.get("alwaysOn"):
        return guest
    return {**guest, "tags": [DEFAULT_ALWAYS_ON_TAG, *guest.get("tags", [])]}


def guests(sites: list[dict], location: str | None = None, status: str | None = None) -> list[dict]:
    return [
        {**_header(site),
         "guests": [_with_all_tags(guest) for guest in site["guests"] if not status or guest["status"] == status]}
        for site in select_sites(sites, location)
    ]


def hardware(sites: list[dict], location: str | None = None) -> list[dict]:
    """`hardware` is None when the monitor has not read it yet or may not see it."""
    return [{**_header(site), "hardware": site["hardware"]} for site in select_sites(sites, location)]
