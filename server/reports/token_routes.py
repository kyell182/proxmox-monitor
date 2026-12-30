"""Making and withdrawing the tokens of agents, for administrators."""
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import Field

from auth.dependencies import require_admin
from reports.token_store import SITE_ID_PATTERN
from sites.model import ApiModel

router = APIRouter(prefix="/api/settings/agents", dependencies=[Depends(require_admin)])


class AgentView(ApiModel):
    site_id: str
    created_at: int
    # None when the agent has not reported since the server started.
    seconds_since_report: int | None
    # It fetches commands, so approved proposals can be carried out there.
    can_act: bool = False


class NewAgent(ApiModel):
    site_id: str = Field(pattern=SITE_ID_PATTERN)


class IssuedToken(ApiModel):
    site_id: str
    token: str


@router.get("", response_model=list[AgentView])
def list_agents(request: Request) -> list[AgentView]:
    reports = request.app.state.agent_source
    queue = getattr(request.app.state, "command_queue", None)
    return [
        AgentView(site_id=site_id, created_at=made, seconds_since_report=reports.seconds_since(site_id),
                  can_act=bool(queue) and queue.is_listening(site_id))
        for site_id, made in request.app.state.token_store.sites().items()
    ]


@router.post("", response_model=IssuedToken, status_code=201)
def create(request: Request, wanted: NewAgent) -> IssuedToken:
    # The id of a connection is allowed: the traffic counter of that location reports with such a token.
    if wanted.site_id in request.app.state.token_store.sites():
        raise HTTPException(status_code=422, detail="Voor die locatie is er al een token; trek dat eerst in")
    return IssuedToken(site_id=wanted.site_id, token=request.app.state.token_store.create(wanted.site_id))


@router.delete("/{site_id}", status_code=204)
def revoke(request: Request, site_id: str) -> None:
    if not request.app.state.token_store.revoke(site_id):
        raise HTTPException(status_code=404, detail="Dit token bestaat niet meer")
    request.app.state.agent_source.forget(site_id)
    if queue := getattr(request.app.state, "command_queue", None):
        queue.forget(site_id)
