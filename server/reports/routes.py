"""What agents send in. Their token takes the place of a login."""
from fastapi import APIRouter, Depends, Header, HTTPException, Request

from history.point import HistoryPoint, LinePoint
from history.routes import Timeframe
from shared.tokens import bearer_token
from sites.model import ApiModel, Flow, Site

router = APIRouter(prefix="/api/agent")


class FlowReport(ApiModel):
    node: str
    flows: list[Flow]


class ReportAnswer(ApiModel):
    """What the monitor asks back: per period the servers, guests and storages someone is looking at."""

    wanted: dict[str, list[str]]


def reporting_site(request: Request, authorization: str | None = Header(default=None)) -> str:
    """The site this token may report for. Agents cannot log in through a browser, so the token is their login."""
    token = bearer_token(authorization)
    site_id = request.app.state.token_store.site_for(token) if token else None
    if site_id is None:
        raise HTTPException(status_code=401, detail="Ongeldig token", headers={"WWW-Authenticate": "Bearer"})
    return site_id


@router.post("/report", response_model=ReportAnswer)
async def report(request: Request, site: Site, reporter: str = Depends(reporting_site)) -> ReportAnswer:
    if site.id != reporter:
        raise HTTPException(status_code=403, detail="Dit token hoort bij een andere locatie")
    request.app.state.agent_source.receive(site)
    return ReportAnswer(wanted=request.app.state.agent_source.wanted_lines(reporter))


@router.post("/flows", status_code=204)
async def report_flows(request: Request, body: FlowReport, reporter: str = Depends(reporting_site)) -> None:
    request.app.state.flow_store.receive(reporter, body.node, body.flows)


@router.put("/history/{timeframe}", status_code=204)
async def report_history(request: Request, timeframe: Timeframe, points: list[HistoryPoint], reporter: str = Depends(reporting_site)) -> None:
    request.app.state.agent_source.receive_history(reporter, timeframe, points)


@router.put("/lines/{timeframe}", status_code=204)
async def report_lines(request: Request, timeframe: Timeframe, lines: dict[str, list[LinePoint]], reporter: str = Depends(reporting_site)) -> None:
    request.app.state.agent_source.receive_lines(reporter, timeframe, lines)
