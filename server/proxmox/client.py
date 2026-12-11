import httpx

from shared.settings import ProxmoxSettings

REQUEST_TIMEOUT_SECONDS = 10.0


class ProxmoxClient:
    """Read-only access to the Proxmox API with an API token."""

    def __init__(self, settings: ProxmoxSettings) -> None:
        self._http = httpx.AsyncClient(
            base_url=f"{settings.url}/api2/json",
            headers={"Authorization": f"PVEAPIToken={settings.token_id}={settings.token_secret}"},
            verify=settings.ca_file or True,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )

    async def cluster_resources(self) -> list[dict]:
        response = await self._http.get("/cluster/resources")
        response.raise_for_status()
        return response.json()["data"]

    async def close(self) -> None:
        await self._http.aclose()
