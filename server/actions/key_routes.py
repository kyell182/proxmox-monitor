"""The public key a person puts into a container to open it for scripts."""

from fastapi import APIRouter, Depends, Request

from auth.dependencies import require_admin

router = APIRouter(prefix="/api/settings/script-key", dependencies=[Depends(require_admin)])


@router.get("")
def read_key(request: Request) -> dict:
    return {"publicKey": request.app.state.actions.reach.script_key.public()}
