"""The only code that changes something in Proxmox. It uses its own token, limited to one pool."""

import asyncio
import ssl

from urllib.parse import quote

import httpx

from actions.cluster.refusal_text import refusal_text
from actions.cluster.screen_door import ScreenDoor
from proxmox.client import build_ssl_context
from proxmox.topology import static_ip
from shared.action_limits import ActionLimits
from shared.settings import ActionSettings

TIMEOUT_SECONDS = 30.0
TASK_POLL_SECONDS = 1.0
TASK_MAX_POLLS = 600
# A backup of a big machine takes hours.
BACKUP_MAX_POLLS = 4 * 3600
TASK_LOG_LINES = 200
ADDRESS_POLLS = 60
IMPORT_MAX_POLLS = 1800
# A new VM first installs the guest agent, which takes a few minutes on a slow line.
AGENT_POLLS = 420
# Proxmox also offers templates for other processors; those do not start on an ordinary server.
FOREIGN_ARCHITECTURE = "_arm64"
DISK_FORMATS = ("qcow2", "raw", "vmdk")


def agent_ip(answer: dict | None) -> str | None:
    """The first real IPv4 address in what the guest agent told."""
    for card in (answer or {}).get("result", []):
        for address in card.get("ip-addresses", []):
            ip = address.get("ip-address", "")
            if address.get("ip-address-type") == "ipv4" and not ip.startswith(("127.", "169.254.")):
                return ip
    return None


class ProxmoxWriter:
    def __init__(self, settings: ActionSettings, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.pool, self.storage, self.bridge = settings.pool, settings.storage, settings.bridge
        self.always_on_tag = settings.always_on_tag.lower()
        self.allows_scripts = settings.scripts
        self.allows_exercises = settings.exercises
        self.backup_storage = settings.backup_storage
        self.vlans = settings.vlans
        self.limits = settings.limits or ActionLimits()
        self._template_storage = settings.template_storage
        self._image_storage = settings.image_storage
        self.vm_snippet = settings.vm_snippet
        self._url = settings.url
        self.install_url = settings.install_url
        self.screen_model = settings.screen_model
        self._authorization = f"PVEAPIToken={settings.token_id}={settings.token_secret}"
        self._ssl = build_ssl_context(settings.ca_file) if settings.ca_file else ssl.create_default_context()
        self._http = httpx.AsyncClient(
            base_url=f"{settings.url}/api2/json",
            headers={"Authorization": self._authorization},
            verify=build_ssl_context(settings.ca_file) if settings.ca_file else True,
            timeout=TIMEOUT_SECONDS,
            transport=transport,
        )

    async def resources(self) -> list[dict]:
        return await self._call("GET", "/cluster/resources")

    async def time_zone(self, node: str) -> str:
        """Empty when Proxmox does not tell; a machine can be made without it."""
        try:
            told = await self._call("GET", f"/nodes/{node}/time")
        except RuntimeError:
            return ""
        return str(told.get("timezone", "")) if isinstance(told, dict) else ""

    async def os_templates(self, resources: list[dict]) -> dict[str, str]:
        """Volume of every operating system template -> the first node that has it."""
        found: dict[str, str] = {}
        for node in sorted(item["node"] for item in resources if item.get("type") == "node"):
            path = f"/nodes/{node}/storage/{self._template_storage}/content?content=vztmpl"
            for entry in await self._call("GET", path):
                if FOREIGN_ARCHITECTURE not in entry["volid"]:
                    found.setdefault(entry["volid"], node)
        return found

    async def isos(self, resources: list[dict]) -> dict[str, str]:
        """Volume of every installation ISO -> the first node that has it."""
        found: dict[str, str] = {}
        for node in sorted(item["node"] for item in resources if item.get("type") == "node"):
            path = f"/nodes/{node}/storage/{self._image_storage}/content?content=iso"
            for entry in await self._call("GET", path):
                if entry.get("format") == "iso" and "arm64" not in entry["volid"]:
                    found.setdefault(entry["volid"], node)
        return found

    def console_url(self, node: str, vmid: int, name: str) -> str:
        """The screen of a VM in Proxmox itself; the person logs in there with their own account."""
        return f"{self._url}/?console=kvm&novnc=1&vmid={vmid}&vmname={quote(name)}&node={quote(node)}"

    async def images(self, resources: list[dict]) -> dict[str, str]:
        """Volume of every cloud image -> the first node that has it."""
        found: dict[str, str] = {}
        for node in sorted(item["node"] for item in resources if item.get("type") == "node"):
            path = f"/nodes/{node}/storage/{self._image_storage}/content?content=import"
            for entry in await self._call("GET", path):
                if entry.get("format") in DISK_FORMATS and "arm64" not in entry["volid"]:
                    found.setdefault(entry["volid"], node)
        return found

    async def privileges(self, vmid: int) -> set[str]:
        """What this token may do with one machine, however that right was given."""
        granted = await self._call("GET", f"/access/permissions?path=/vms/{vmid}")
        return {name for rights in granted.values() for name in rights}

    async def config(self, node: str, kind: str, vmid: int) -> dict:
        return await self._call("GET", f"/nodes/{node}/{kind}/{vmid}/config")

    async def is_vlan_aware(self, node: str, bridge: str) -> bool | None:
        """None when the token may not look at the network of the server."""
        cards = await self.network_cards(node)
        found = next((card for card in cards if card.get("iface") == bridge), None)
        return bool(found.get("bridge_vlan_aware")) if found else None

    async def network_cards(self, node: str) -> list[dict]:
        """Empty when the token may not look at the network of the server."""
        try:
            return await self._call("GET", f"/nodes/{node}/network") or []
        except RuntimeError:
            return []

    async def dns_server(self, node: str) -> str:
        """The first one the server uses; empty when the token may not look."""
        try:
            told = await self._call("GET", f"/nodes/{node}/dns")
        except RuntimeError:
            return ""
        return str(told.get("dns1", "")) if isinstance(told, dict) else ""

    async def next_id(self) -> int:
        return int(await self._call("GET", "/cluster/nextid"))

    async def is_free(self, vmid: int) -> bool:
        """Also sees machines outside the pool, which the token cannot list."""
        try:
            await self._call("GET", f"/cluster/nextid?vmid={vmid}")
        except RuntimeError:  # Proxmox refuses a number that is taken.
            return False
        return True

    async def create_container(self, node: str, data: dict) -> list[str]:
        return await self._finish(node, await self._call("POST", f"/nodes/{node}/lxc", data))

    async def create_vm(self, node: str, data: dict) -> list[str]:
        # Copying the image into the storage takes longer than making a container.
        return await self._finish(node, await self._call("POST", f"/nodes/{node}/qemu", data), IMPORT_MAX_POLLS)

    async def delete(self, node: str, kind: str, vmid: int) -> list[str]:
        return await self._finish(node, await self._call("DELETE", f"/nodes/{node}/{kind}/{vmid}"))

    async def is_running(self, node: str, vmid: int) -> bool:
        try:
            told = await self._call("GET", f"/nodes/{node}/qemu/{vmid}/status/current")
        except RuntimeError:  # Also when it no longer exists.
            return False
        return told.get("status") == "running"

    async def screen_door(self, node: str, vmid: int) -> ScreenDoor:
        """A way to the screen of a VM, valid for a moment; needs VM.Console."""
        path = f"/nodes/{node}/qemu/{vmid}"
        proxy = await self._call("POST", f"{path}/vncproxy", {"websocket": 1, "generate-password": 1})
        query = f"port={proxy['port']}&vncticket={quote(proxy['ticket'], safe='')}"
        url = f"{self._url.replace('https://', 'wss://', 1)}/api2/json{path}/vncwebsocket?{query}"
        return ScreenDoor(url, proxy["password"], {"Authorization": self._authorization}, self._ssl)

    async def send_key(self, node: str, vmid: int, key: str) -> None:
        """One key on the keyboard of a VM; needs VM.Console."""
        await self._call("PUT", f"/nodes/{node}/qemu/{vmid}/sendkey", {"key": key})

    async def vm_address(self, node: str, vmid: int, seconds: float = 0) -> str:
        """Asked of the guest agent, which first has to be installed at the first start."""
        for _ in range(int(seconds / TASK_POLL_SECONDS) if seconds else AGENT_POLLS):
            try:
                answer = await self._call("GET", f"/nodes/{node}/qemu/{vmid}/agent/network-get-interfaces")
            except RuntimeError:  # Proxmox refuses as long as the agent does not answer.
                answer = None
            if address := agent_ip(answer):
                return address
            await asyncio.sleep(TASK_POLL_SECONDS)
        raise RuntimeError("De VM gaf geen netwerkadres door. Controleer DHCP en het bestand uit ACTIONS_VM_SNIPPET.")

    async def clone(self, node: str, kind: str, template: int, new_id: int, name: str) -> list[str]:
        name_field = "name" if kind == "qemu" else "hostname"
        data = {"newid": new_id, name_field: name, "pool": self.pool}
        return await self._finish(node, await self._call("POST", f"/nodes/{node}/{kind}/{template}/clone", data))

    async def configure(self, node: str, kind: str, vmid: int, changes: dict) -> None:
        await self._call("PUT", f"/nodes/{node}/{kind}/{vmid}/config", changes)

    async def snapshot(self, node: str, kind: str, vmid: int, name: str, description: str) -> list[str]:
        data = {"snapname": name, "description": description}
        return await self._finish(node, await self._call("POST", f"/nodes/{node}/{kind}/{vmid}/snapshot", data))

    async def backup(self, node: str, vmid: int, storage: str) -> list[str]:
        # Without `remove` Proxmox would prune older backups by the rules of the storage.
        data = {"vmid": vmid, "storage": storage, "mode": "snapshot", "compress": "zstd", "remove": 0}
        return await self._finish(node, await self._call("POST", f"/nodes/{node}/vzdump", data), BACKUP_MAX_POLLS)

    async def snapshots(self, node: str, kind: str, vmid: int) -> list[dict]:
        return await self._call("GET", f"/nodes/{node}/{kind}/{vmid}/snapshot")

    async def rollback(self, node: str, kind: str, vmid: int, name: str) -> list[str]:
        return await self._finish(node, await self._call("POST", f"/nodes/{node}/{kind}/{vmid}/snapshot/{name}/rollback"))

    async def resize(self, node: str, kind: str, vmid: int, disk: str, size: str) -> list[str]:
        task = await self._call("PUT", f"/nodes/{node}/{kind}/{vmid}/resize", {"disk": disk, "size": size})
        # Older versions of Proxmox are done at once and give no task.
        return await self._finish(node, task) if task else []

    async def start(self, node: str, kind: str, vmid: int) -> list[str]:
        return await self.power(node, kind, vmid, "start")

    async def power(self, node: str, kind: str, vmid: int, command: str) -> list[str]:
        return await self._finish(node, await self._call("POST", f"/nodes/{node}/{kind}/{vmid}/status/{command}"))

    async def address(self, node: str, vmid: int) -> str:
        """The address a running container got, which with DHCP takes a moment."""
        for _ in range(ADDRESS_POLLS):
            for card in await self._call("GET", f"/nodes/{node}/lxc/{vmid}/interfaces") or []:
                if card["name"] != "lo" and (address := static_ip(card.get("inet"))):
                    return address
            await asyncio.sleep(TASK_POLL_SECONDS)
        raise RuntimeError("De container kreeg geen netwerkadres. Controleer of er op dat netwerk (en VLAN) een DHCP-server antwoordt.")

    async def close(self) -> None:
        await self._http.aclose()

    async def _finish(self, node: str, task: str, max_polls: int = TASK_MAX_POLLS) -> list[str]:
        """Proxmox answers at once with a task; this waits until it is done and returns its warnings."""
        for _ in range(max_polls):
            status = await self._call("GET", f"/nodes/{node}/tasks/{task}/status")
            if status["status"] == "stopped":
                exit_status = status.get("exitstatus", "")
                # "WARNINGS: 1" means that it did succeed.
                if exit_status.startswith("WARNINGS"):
                    return await self._warnings(node, task)
                if exit_status != "OK":
                    raise RuntimeError(f"Proxmox: {exit_status}")
                return []
            await asyncio.sleep(TASK_POLL_SECONDS)
        raise RuntimeError("Proxmox is nog niet klaar. Kijk in Proxmox onder Tasks.")

    async def _warnings(self, node: str, task: str) -> list[str]:
        lines = await self._call("GET", f"/nodes/{node}/tasks/{task}/log?limit={TASK_LOG_LINES}")
        return [line["t"].strip() for line in lines if line["t"].strip().startswith("WARN")]

    async def _call(self, method: str, path: str, data: dict | None = None):
        response = await self._http.request(method, path, data=data)
        if response.is_error:
            raise RuntimeError(refusal_text(response.status_code, response.reason_phrase))
        return response.json()["data"]
