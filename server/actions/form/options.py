"""What the form can offer: what Proxmox has ready, what still fits and what is allowed. Changes nothing."""

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.install.families import family_of
from actions.kinds.creating.clone import templates_in
from actions.rules.capacity import memory_room, storage_room
from shared.api_model import ApiModel


class Source(ApiModel):
    name: str
    node: str
    # Only a template has settings of its own.
    memory_mb: int | None = None
    cores: int | None = None
    # An ISO the monitor can let install by itself.
    auto: bool = False


class Room(ApiModel):
    """What new machines may still take on a server. None when the token cannot see it."""

    node: str
    memory_mb: int | None
    disk_gb: int | None


class Allowed(ApiModel):
    machines: int
    memory_gb: int
    cores: int
    disk_gb: int


class Options(ApiModel):
    vms: list[Source]
    isos: list[Source]
    auto_install: bool
    # Whether an AI may install from an ISO without an answer file.
    screen_install: bool = False
    # Whether packages and a script can follow such an installation.
    screen_scripts: bool = False
    containers: list[Source]
    clones: list[Source]
    rooms: list[Room]
    storage: str
    vlans: list[int]
    limits: Allowed
    container_scripts: bool
    vm_scripts: bool
    # Whether the school functions are on.
    exercises: bool = False


def _volumes(found: dict[str, str]) -> list[Source]:
    return sorted((Source(name=volume.rsplit("/", 1)[-1], node=node) for volume, node in found.items()),
                  key=lambda source: source.name)


def _isos(found: dict[str, str]) -> list[Source]:
    return [source.model_copy(update={"auto": family_of(source.name) is not None}) for source in _volumes(found)]


async def read_options(writer: ProxmoxWriter) -> Options:
    resources = await writer.resources()
    nodes = sorted(item["node"] for item in resources if item.get("type") == "node")
    limits = writer.limits
    return Options(
        vms=_volumes(await writer.images(resources)),
        isos=_isos(await writer.isos(resources)),
        auto_install=bool(writer.install_url),
        screen_install=bool(writer.screen_model),
        screen_scripts=bool(writer.screen_model and writer.allows_scripts and writer.install_url),
        containers=_volumes(await writer.os_templates(resources)),
        clones=[Source(name=one.name, node=one.node, memory_mb=one.memory_mb, cores=one.cores)
                for one in templates_in(resources, writer.pool)],
        rooms=[Room(node=node, memory_mb=memory_room(resources, node), disk_gb=storage_room(resources, node, writer.storage))
               for node in nodes],
        storage=writer.storage, vlans=sorted(writer.vlans),
        limits=Allowed(machines=limits.machines, memory_gb=limits.memory_gb, cores=limits.cores, disk_gb=limits.disk_gb),
        container_scripts=writer.allows_scripts, vm_scripts=bool(writer.allows_scripts and writer.vm_snippet),
        exercises=writer.allows_exercises,
    )
