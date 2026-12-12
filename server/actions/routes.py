"""The page where a person decides. An AI has no way in here: it takes a logged-in administrator."""

from fastapi import APIRouter, Depends, Header, HTTPException, Request

from actions.model import Proposal
from actions.planning import Refusal
from auth.dependencies import require_admin
from auth.user import SessionUser
from shared.api_model import ApiModel

router = APIRouter(prefix="/api/proposals", dependencies=[Depends(require_admin)])


class Approval(ApiModel):
    # The root password for new containers, typed by the person who approves.
    password: str = ""


def _from_our_page(x_requested_by: str = Header(default="")) -> None:
    """A form on another website cannot set this header."""
    if x_requested_by != "proxmox-monitor":
        raise HTTPException(status_code=403, detail="Alleen vanaf de eigen webpagina.")


@router.get("", response_model=list[Proposal])
def list_proposals(request: Request) -> list[Proposal]:
    return request.app.state.actions.recent()


@router.post("/{proposal_id}/approve", response_model=Proposal, dependencies=[Depends(_from_our_page)])
async def approve(proposal_id: str, approval: Approval, request: Request,
                  user: SessionUser = Depends(require_admin)) -> Proposal:
    try:
        return request.app.state.actions.approve(proposal_id, user.username, approval.password)
    except Refusal as refusal:
        raise HTTPException(status_code=409, detail=str(refusal)) from refusal


@router.post("/{proposal_id}/reject", status_code=204, dependencies=[Depends(_from_our_page)])
def reject(proposal_id: str, request: Request) -> None:
    try:
        request.app.state.actions.reject(proposal_id)
    except Refusal as refusal:
        raise HTTPException(status_code=409, detail=str(refusal)) from refusal
