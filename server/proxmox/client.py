"""Reading from the Proxmox API. Writing is done elsewhere, with another token."""
import ssl

import httpx

from shared.settings import ProxmoxSettings

REQUEST_TIMEOUT_SECONDS = 10.0


def build_ssl_context(ca_file: str | None = None, ca_pem: str | None = None) -> ssl.SSLContext:
    """Trusts the given CA. Proxmox's own root CA has no key-usage extension, which Python's
    strict mode (default since 3.13) refuses; the chain and host name are still checked."""
    context = ssl.create_default_context(cafile=ca_file, cadata=ca_pem)
    context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return context


class ProxmoxClient:
    """Read-only access to the Proxmox API with an API token.

    A cluster answers on every node, so when an address does not respond the next one is used."""

    def __init__(self, settings: ProxmoxSettings, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._urls = [settings.url, *settings.fallback_urls]
        has_own_ca = bool(settings.ca_file or settings.ca_pem)
        self._http = httpx.AsyncClient(
            headers={"Authorization": f"PVEAPIToken={settings.token_id}={settings.token_secret}"},
            verify=build_ssl_context(settings.ca_file, settings.ca_pem) if has_own_ca else True,
            timeout=REQUEST_TIMEOUT_SECONDS,
            transport=transport,
        )

    async def cluster_resources(self) -> list[dict]:
        return await self._get("/cluster/resources")

    async def rrd_data(self, path: str, timeframe: str) -> list[dict]:
        """Proxmox's own history (what its web interface draws) for a node, storage or guest."""
        return await self._get(f"{path}/rrddata", {"timeframe": timeframe})

    async def node_time(self, node: str) -> dict:
        return await self._get(f"/nodes/{node}/time")

    async def node_network(self, node: str) -> list[dict]:
        return await self._get(f"/nodes/{node}/network")

    async def guest_config(self, node: str, kind: str, vmid: int) -> dict:
        return await self._get(f"/nodes/{node}/{kind}/{vmid}/config")

    async def container_interfaces(self, node: str, vmid: int) -> list[dict]:
        return await self._get(f"/nodes/{node}/lxc/{vmid}/interfaces") or []

    async def disks(self, node: str) -> list[dict]:
        return await self._get(f"/nodes/{node}/disks/list")

    async def disk_smart(self, node: str, device: str) -> dict:
        return await self._get(f"/nodes/{node}/disks/smart", {"disk": device})

    async def zfs_pools(self, node: str) -> list[dict]:
        return await self._get(f"/nodes/{node}/disks/zfs")

    async def zfs_pool(self, node: str, name: str) -> dict:
        return await self._get(f"/nodes/{node}/disks/zfs/{name}")

    async def node_status(self, node: str) -> dict:
        return await self._get(f"/nodes/{node}/status")

    async def node_services(self, node: str) -> list[dict]:
        return await self._get(f"/nodes/{node}/services")

    async def node_certificates(self, node: str) -> list[dict]:
        return await self._get(f"/nodes/{node}/certificates/info")

    async def failed_tasks(self, node: str) -> list[dict]:
        return await self._get(f"/nodes/{node}/tasks", {"errors": 1, "limit": 20})

    async def backup_tasks(self, node: str) -> list[dict]:
        return await self._get(f"/nodes/{node}/tasks", {"typefilter": "vzdump", "limit": 50})

    async def task_log(self, node: str, upid: str) -> list[dict]:
        # Proxmox gives only the first 50 lines unless asked for more.
        return await self._get(f"/nodes/{node}/tasks/{upid}/log", {"limit": 5000})

    async def backup_jobs(self) -> list[dict]:
        return await self._get("/cluster/backup")

    async def guests_without_backup(self) -> list[dict]:
        return await self._get("/cluster/backup-info/not-backed-up")

    async def close(self) -> None:
        await self._http.aclose()

    async def _get(self, path: str, params: dict | None = None):
        failure: httpx.TransportError | None = None
        for url in list(self._urls):
            try:
                response = await self._http.get(f"{url}/api2/json{path}", params=params)
            except httpx.TransportError as error:
                failure = error
                # To the back of the line, so the next request starts with an address that works.
                self._urls.remove(url)
                self._urls.append(url)
                continue
            response.raise_for_status()
            return response.json()["data"]
        raise failure
