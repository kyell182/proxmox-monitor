"""What every new machine made from scratch has: a server, a place on its storage and a network card."""

from typing import ClassVar

from actions.cluster.machine_numbers import number_for
from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.rules.capacity import Demand
from actions.rules.fixed_address import Addressing
from actions.rules.tags import tag_settings
from shared.api_model import ApiModel


class NewMachineAction(ApiModel):
    makes_machines: ClassVar[bool] = True
    # Whether the person approving types a password, and may name a user.
    asks_account: ClassVar[bool] = True
    node: str
    # From the settings, never chosen by the AI.
    storage: str
    bridge: str
    memory_mb: int
    cores: int
    disk_gb: int
    vlan: int | None = None
    start: bool = True
    # None: the machine asks DHCP.
    fixed: Addressing | None = None
    # None: Proxmox picks the numbers.
    first_id: int | None = None
    tags: list[str] = []

    @property
    def needs_password(self) -> bool:
        return self.asks_account

    @property
    def allows_username(self) -> bool:
        return self.asks_account

    def demand(self, count: int) -> Demand:
        memory = count * self.memory_mb if self.start else 0
        return Demand(self.node, memory, self.storage, count * self.disk_gb)

    async def target(self, writer: ProxmoxWriter, position: int) -> int:
        return await number_for(writer, self.first_id, position)

    async def give_tags(self, writer: ProxmoxWriter, kind: str, vmid: int) -> None:
        """Right after making it, not while making it: the machine is not in the pool yet then, and Proxmox
        refuses the whole machine to a token that may only set tags on the machines of the pool."""
        settings = tag_settings(self.tags, self.vlan)
        if not settings:
            return
        try:
            await writer.configure(self.node, kind, vmid, settings)
        except RuntimeError as error:  # A missing tag such as ai-no-delete has to be noticed.
            raise RuntimeError(f"De machine is aangemaakt, maar de tags zetten lukte niet: {error}") from error

    def network_card(self, first: str, address: str = "") -> str:
        """As Proxmox writes it; `first` is the model or the name of the card."""
        parts = [first, f"bridge={self.bridge}", address, f"tag={self.vlan}" if self.vlan else ""]
        return ",".join(part for part in parts if part)

    def size_rows(self) -> list[tuple[str, str]]:
        return [("Geheugen per machine", f"{self.memory_mb} MB"), ("Processors", str(self.cores)),
                ("Schijf", f"{self.disk_gb} GB op {self.storage}")]

    def network_text(self) -> str:
        return f"{self.bridge}, {f'VLAN {self.vlan}' if self.vlan else 'geen VLAN'}"

    def addressed_network_row(self) -> tuple[str, str]:
        """For a machine that the monitor gives its network settings."""
        return "Netwerk", f"{self.network_text()}, {self.fixed.describe() if self.fixed else 'adres via DHCP'}"
