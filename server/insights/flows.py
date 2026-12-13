"""Who sends how much to whom, with names. Pure."""

from mcp_endpoint.summaries import select_sites

TOP = 20
BITS_PER_MBIT = 1_000_000
NOT_MEASURED = ("Er is niets gemeten. Wie met wie praat vraagt de teller op de Proxmox-host (zie docs/agent.md), "
                "of er is nu geen verkeer tussen machines.")


def _talkers(site: dict) -> list[dict]:
    names = {guest["id"]: guest["name"] for guest in site["guests"]}
    busiest = sorted(site.get("flows", []), key=lambda flow: flow["bitsPerSecond"], reverse=True)[:TOP]
    return [
        {"van": names.get(flow["source"], flow["source"]), "naar": names.get(flow["target"], flow["target"]),
         "mbit": round(flow["bitsPerSecond"] / BITS_PER_MBIT, 2)}
        for flow in busiest
    ]


def traffic(sites: list[dict], location: str | None = None) -> list[dict]:
    return [{"location": site["name"], "verkeer": _talkers(site) or NOT_MEASURED} for site in select_sites(sites, location)]
