"""The public key a person puts into a container to open it for scripts."""

from fastapi import APIRouter, Depends, Request

from actions.cluster.machines import PROTECTED_TAG
from actions.kinds.upkeep.existing_script import SCRIPT_TAG
from auth.dependencies import require_admin
from shared.api_model import ApiModel
from sites.model import Site

router = APIRouter(prefix="/api/settings/script-key", dependencies=[Depends(require_admin)])


class Container(ApiModel):
    vmid: int
    name: str
    node: str
    is_open: bool


class ScriptKeyInfo(ApiModel):
    public_key: str
    # The containers scripts could be opened for: those of the location the proposals run on.
    containers: list[Container]


def _containers(site: Site | None) -> list[Container]:
    found = [
        Container(vmid=int(guest.id.split("/")[-1]), name=guest.name, node=guest.node, is_open=SCRIPT_TAG in guest.tags)
        for guest in (site.guests if site else [])
        if guest.kind == "container" and PROTECTED_TAG not in guest.tags
    ]
    return sorted(found, key=lambda container: container.vmid)


@router.get("", response_model=ScriptKeyInfo)
async def read_key(request: Request) -> ScriptKeyInfo:
    actions = request.app.state.actions
    site = await actions.site.find() if actions.site else None
    return ScriptKeyInfo(public_key=actions.reach.script_key.public(), containers=_containers(site))
