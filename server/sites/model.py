from typing import Literal

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    """Serialised in camelCase so the web page can use the data as it is."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Nic(ApiModel):
    bridge: str
    vlan: int | None = None
    ip: str | None = None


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


class ClusterNode(ApiModel):
    name: str
    is_online: bool
    uptime_seconds: int
    cpu: float
    memory: float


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
