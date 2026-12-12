"""What a screen may read with its link: only the locations chosen for it, and nothing can be changed."""

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request

from history.routes import SiteHistory, Timeframe
from screens.model import ScreenData, ScreenView
from shared.tokens import bearer_token

router = APIRouter(prefix="/api/screen")


def current_screen(request: Request, authorization: str | None = Header(default=None)) -> ScreenView:
    token = bearer_token(authorization)
    screen = request.app.state.screen_store.by_token(token) if token else None
    if screen is None:
        raise HTTPException(status_code=401, detail="Deze schermlink is niet (meer) geldig")
    return screen


def _may_see(screen: ScreenView, site_id: str) -> bool:
    return not screen.site_ids or site_id in screen.site_ids


@router.get("", response_model=ScreenData)
def screen_data(request: Request, screen: ScreenView = Depends(current_screen)) -> ScreenData:
    sites = [site for site in request.app.state.snapshot.sites() if _may_see(screen, site.id)]
    return ScreenData(screen=screen, sites=sites)


@router.get("/history/{site_id}", response_model=SiteHistory)
async def screen_history(
    request: Request, site_id: str, timeframe: Timeframe = Query("day"), screen: ScreenView = Depends(current_screen)
) -> SiteHistory:
    points = await request.app.state.history_source.history(site_id, timeframe) if _may_see(screen, site_id) else None
    if points is None:
        raise HTTPException(status_code=404, detail="Onbekende locatie")
    return SiteHistory(site_id=site_id, timeframe=timeframe, points=points)
