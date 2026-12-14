"""Where an agent fetches commands and says how they went. Its token is its login."""

from fastapi import APIRouter, Depends, Request, Response

from actions.proposal.model import Proposal
from reports.routes import reporting_site
from shared.api_model import ApiModel

router = APIRouter(prefix="/api/agent")


class Command(ApiModel):
    id: str
    command: dict


@router.get("/commands", response_model=Command, responses={204: {}})
async def next_command(request: Request, reporter: str = Depends(reporting_site)):
    found = await request.app.state.command_queue.next(reporter)
    return Command(id=found[0], command=found[1]) if found else Response(status_code=204)


@router.post("/commands/{command_id}", status_code=204)
async def answer_command(command_id: str, reply: dict, request: Request, reporter: str = Depends(reporting_site)) -> None:
    request.app.state.command_queue.answer(reporter, command_id, reply)


@router.put("/proposals", status_code=204)
async def report_proposal(proposal: Proposal, request: Request, reporter: str = Depends(reporting_site)) -> None:
    request.app.state.remote_proposals.update(reporter, proposal)
