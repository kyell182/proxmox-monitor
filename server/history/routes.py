"""The API the graphs are drawn from."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from auth.dependencies import require_reader
from history.point import HistoryPoint, LinePoint
from history.source import HistorySource
from sites.model import ApiModel

Timeframe = Literal["hour", "day", "week", "month", "year"]

MAX_LINES = 8

# Only reading, so a program with the read key may too.
router = APIRouter(prefix="/api", dependencies=[Depends(require_reader)])


class SiteHistory(ApiModel):
    site_id: str
    timeframe: Timeframe
    points: list[HistoryPoint]


class SiteLines(ApiModel):
    site_id: str
    timeframe: Timeframe
    lines: dict[str, list[LinePoint]]


@router.get("/sites/{site_id}/history/lines", response_model=SiteLines)
async def site_lines(
    request: Request, site_id: str, timeframe: Timeframe = Query("day"), subject: list[str] = Query(..., max_length=MAX_LINES)
) -> SiteLines:
    source: HistorySource = request.app.state.history_source
    lines = await source.lines(site_id, timeframe, subject)
    if lines is None:
        raise HTTPException(status_code=404, detail="Onbekende locatie")
    return SiteLines(site_id=site_id, timeframe=timeframe, lines=lines)


@router.get("/sites/{site_id}/history", response_model=SiteHistory)
async def site_history(request: Request, site_id: str, timeframe: Timeframe = Query("day")) -> SiteHistory:
    source: HistorySource = request.app.state.history_source
    points = await source.history(site_id, timeframe)
    if points is None:
        raise HTTPException(status_code=404, detail="Onbekende locatie")
    return SiteHistory(site_id=site_id, timeframe=timeframe, points=points)
