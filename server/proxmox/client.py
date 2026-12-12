import ssl

import httpx

from shared.settings import ProxmoxSettings

REQUEST_TIMEOUT_SECONDS = 10.0


def build_ssl_context(ca_file: str) -> ssl.SSLContext:
    """Trusts the given CA. Proxmox's own root CA has no key-usage extension, which Python's
    strict mode (default since 3.13) refuses; the chain and host name are still checked."""
    context = ssl.create_default_context(cafile=ca_file)
    context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return context


class ProxmoxClient:
    """Read-only access to the Proxmox API with an API token."""

    def __init__(self, settings: ProxmoxSettings) -> None:
        self._http = httpx.AsyncClient(
            base_url=f"{settings.url}/api2/json",
            headers={"Authorization": f"PVEAPIToken={settings.token_id}={settings.token_secret}"},
            verify=build_ssl_context(settings.ca_file) if settings.ca_file else True,
            timeout=REQUEST_TIMEOUT_SECONDS,
        )

    async def cluster_resources(self) -> list[dict]:
        response = await self._http.get("/cluster/resources")
        response.raise_for_status()
        return response.json()["data"]

    async def rrd_data(self, path: str, timeframe: str) -> list[dict]:
        """Proxmox's own history (what its web interface draws) for a node, storage or guest."""
        response = await self._http.get(f"{path}/rrddata", params={"timeframe": timeframe})
        response.raise_for_status()
        return response.json()["data"]

    async def node_network(self, node: str) -> list[dict]:
        response = await self._http.get(f"/nodes/{node}/network")
        response.raise_for_status()
        return response.json()["data"]

    async def guest_config(self, node: str, kind: str, vmid: int) -> dict:
        response = await self._http.get(f"/nodes/{node}/{kind}/{vmid}/config")
        response.raise_for_status()
        return response.json()["data"]

    async def container_interfaces(self, node: str, vmid: int) -> list[dict]:
        response = await self._http.get(f"/nodes/{node}/lxc/{vmid}/interfaces")
        response.raise_for_status()
        return response.json()["data"] or []

    async def close(self) -> None:
        await self._http.aclose()
