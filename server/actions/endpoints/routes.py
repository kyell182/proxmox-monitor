"""The page where a person decides. An AI has no way in here: it takes a logged-in administrator."""

from fastapi import APIRouter, Depends, Header, HTTPException, Request

from actions.proposal.answers import Answers
from actions.proposal.model import Proposal
from actions.rules.planning import Refusal
from auth.dependencies import require_admin
from auth.user import SessionUser

router = APIRouter(prefix="/api/proposals", dependencies=[Depends(require_admin)])


def _from_our_page(x_requested_by: str = Header(default="")) -> None:
    """A form on another website cannot set this header."""
    if x_requested_by != "proxmox-monitor":
        raise HTTPException(status_code=403, detail="Alleen vanaf de eigen webpagina.")


@router.get("", response_model=list[Proposal])
def list_proposals(request: Request) -> list[Proposal]:
    desk = request.app.state.desk
    if not desk.is_offered():
        raise HTTPException(status_code=404, detail="Er is niets dat voorstellen kan uitvoeren.")
    return desk.recent()


@router.post("/{proposal_id}/approve", response_model=Proposal, dependencies=[Depends(_from_our_page)])
async def approve(proposal_id: str, answers: Answers, request: Request,
                  user: SessionUser = Depends(require_admin)) -> Proposal:
    try:
        return await request.app.state.desk.approve(proposal_id, user.username, answers)
    except Refusal as refusal:
        raise HTTPException(status_code=409, detail=str(refusal)) from refusal


@router.post("/{proposal_id}/reject", status_code=204, dependencies=[Depends(_from_our_page)])
async def reject(proposal_id: str, request: Request) -> None:
    try:
        await request.app.state.desk.reject(proposal_id)
    except Refusal as refusal:
        raise HTTPException(status_code=409, detail=str(refusal)) from refusal
