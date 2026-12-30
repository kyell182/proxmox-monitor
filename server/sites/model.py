"""What the monitor knows about a location. The web page has the same shape in TypeScript."""
from typing import Literal

from attention.model import AttentionItem
from hardware.model import Hardware
from shared.api_model import ApiModel


class Nic(ApiModel):
    bridge: str
    vlan: int | None = None
    ip: str | None = None
    # The VLANs a trunk card lets through, as Proxmox writes them: `10;20;30`.
    trunks: str | None = None


class Bridge(ApiModel):
    id: str
    name: str
    node: str
    ports: list[str]
    address: str | None = None


class Flow(ApiModel):
    """What one guest sends to another, measured on the Proxmox host."""

    source: str
    target: str
    bits_per_second: float


class Guest(ApiModel):
    id: str
    name: str
    kind: Literal["vm", "container"]
    node: str
    status: Literal["running", "stopped"]
    cpu: float
    memory: float
    disk: float
    download_bits_per_second: float
    upload_bits_per_second: float
    always_on: bool
    nics: list[Nic] = []
    tags: list[str] = []
    uptime_seconds: int = 0
    # What it was given; 0 when an older agent did not send it.
    cores: int = 0
    memory_bytes: int = 0
    disk_bytes: int = 0


class ClusterNode(ApiModel):
    name: str
    is_online: bool
    uptime_seconds: int
    cpu: float
    memory: float
    threads: int = 0
    memory_bytes: int = 0


class Storage(ApiModel):
    id: str
    name: str
    used_bytes: int
    total_bytes: int


class Site(ApiModel):
    id: str
    name: str
    agent_online: bool
    seconds_since_report: int
    nodes: list[ClusterNode]
    storage: list[Storage]
    guests: list[Guest]
    bridges: list[Bridge] = []
    flows: list[Flow] = []
    # None until it has been read once, or when the token may not see it.
    hardware: Hardware | None = None
    # As its Proxmox says; None from an older agent or when the token may not ask.
    time_zone: str | None = None
    utc_offset_minutes: int | None = None
    # Filled in by the server that shows the site, not by an agent.
    attention: list[AttentionItem] = []
