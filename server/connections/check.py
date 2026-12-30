"""The test button for a connection: tries it and says in Dutch what is wrong."""
import httpx

from connections.model import CheckResult
from proxmox.client import ProxmoxClient
from shared.settings import ProxmoxSettings


def _count(number: int, one: str, many: str) -> str:
    return f"{number} {one if number == 1 else many}"


def _found(resources: list[dict]) -> CheckResult:
    nodes = sum(1 for resource in resources if resource.get("type") == "node")
    guests = sum(1 for resource in resources if resource.get("type") in ("qemu", "lxc") and not resource.get("template"))
    if not nodes:
        return CheckResult(ok=False, message="Verbonden, maar het token ziet niets. Geef het de rol PVEAuditor op pad /.")
    found = f"{_count(nodes, 'server', 'servers')} en {_count(guests, 'VM of container', 'VMs en containers')}"
    return CheckResult(ok=True, message=f"Gelukt: {found} gevonden.")


def _explain(error: httpx.HTTPError) -> str:
    if isinstance(error, httpx.HTTPStatusError):
        if error.response.status_code in (401, 403):
            return "Proxmox weigert het token. Controleer het token-id, het geheim en de rol."
        return f"Proxmox antwoordt met foutcode {error.response.status_code}."
    if "CERTIFICATE_VERIFY_FAILED" in str(error):
        return "Het certificaat van Proxmox wordt niet vertrouwd. Plak het bestand /etc/pve/pve-root-ca.pem van de server."
    return "Geen verbinding. Controleer het adres en of de server bereikbaar is (poort 8006)."


async def check_connection(settings: ProxmoxSettings) -> CheckResult:
    """Tries the settings once, without saving anything."""
    client = ProxmoxClient(settings)
    try:
        return _found(await client.cluster_resources())
    except httpx.HTTPError as error:
        return CheckResult(ok=False, message=_explain(error))
    finally:
        await client.close()
