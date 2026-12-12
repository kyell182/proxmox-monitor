import time

from fastapi import APIRouter, Depends, Query, Request

from auth.dependencies import current_user
from history.point import HistoryPoint
from history.store import HistoryStore
from sites.model import ApiModel

MAX_HOURS = 24 * 30
SECONDS_PER_HOUR = 3600

router = APIRouter(prefix="/api", dependencies=[Depends(current_user)])


class SiteHistory(ApiModel):
    site_id: str
    points: list[HistoryPoint]


@router.get("/sites/{site_id}/history", response_model=SiteHistory)
def site_history(request: Request, site_id: str, hours: int = Query(24, ge=1, le=MAX_HOURS)) -> SiteHistory:
    store: HistoryStore = request.app.state.history_store
    end = int(time.time())
    return SiteHistory(site_id=site_id, points=store.since(site_id, end - hours * SECONDS_PER_HOUR, end))
