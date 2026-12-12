from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from auth.dependencies import current_user
from history.point import HistoryPoint
from history.source import HistorySource
from sites.model import ApiModel

Timeframe = Literal["hour", "day", "week", "month", "year"]

router = APIRouter(prefix="/api", dependencies=[Depends(current_user)])


class SiteHistory(ApiModel):
    site_id: str
    timeframe: Timeframe
    points: list[HistoryPoint]


@router.get("/sites/{site_id}/history", response_model=SiteHistory)
async def site_history(request: Request, site_id: str, timeframe: Timeframe = Query("day")) -> SiteHistory:
    source: HistorySource = request.app.state.history_source
    points = await source.history(site_id, timeframe)
    if points is None:
        raise HTTPException(status_code=404, detail="Onbekende locatie")
    return SiteHistory(site_id=site_id, timeframe=timeframe, points=points)
