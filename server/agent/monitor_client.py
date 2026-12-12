import ssl

import httpx

from history.point import HistoryPoint, LinePoint
from sites.model import Site

REQUEST_TIMEOUT_SECONDS = 15.0


class MonitorClient:
    """Sends to the monitor, outbound only. HTTPS_PROXY from the environment is used, so it
    works behind a company proxy; a company CA can be given for the monitor's certificate."""

    def __init__(self, url: str, token: str, ca_file: str | None = None, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._http = httpx.AsyncClient(
            base_url=f"{url}/api/agent",
            headers={"Authorization": f"Bearer {token}"},
            verify=ssl.create_default_context(cafile=ca_file) if ca_file else True,
            timeout=REQUEST_TIMEOUT_SECONDS,
            transport=transport,
        )

    async def send_site(self, site: Site) -> dict[str, list[str]]:
        """Returns which graphs the monitor wants, per period."""
        response = await self._http.post("/report", content=site.model_dump_json(by_alias=True), headers={"Content-Type": "application/json"})
        response.raise_for_status()
        return response.json()["wanted"] if response.content else {}

    async def send_history(self, timeframe: str, points: list[HistoryPoint]) -> None:
        body = "[" + ",".join(point.model_dump_json(by_alias=True) for point in points) + "]"
        response = await self._http.put(f"/history/{timeframe}", content=body, headers={"Content-Type": "application/json"})
        response.raise_for_status()

    async def send_lines(self, timeframe: str, lines: dict[str, list[LinePoint]]) -> None:
        body = {subject: [point.model_dump(by_alias=True) for point in points] for subject, points in lines.items()}
        response = await self._http.put(f"/lines/{timeframe}", json=body)
        response.raise_for_status()

    async def close(self) -> None:
        await self._http.aclose()
