"""What a screen may read with its link: only the locations chosen for it, and nothing can be changed."""

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request

from history.routes import MAX_LINES, SiteHistory, SiteLines, Timeframe
from screens.model import ScreenData, ScreenView
from shared.tokens import bearer_token

router = APIRouter(prefix="/api/screen")


def current_screen(request: Request, authorization: str | None = Header(default=None)) -> ScreenView:
    token = bearer_token(authorization)
    screen = request.app.state.screen_store.by_token(token) if token else None
    if screen is None:
        raise HTTPException(status_code=401, detail="Deze schermlink is niet (meer) geldig")
    return screen


@router.get("", response_model=ScreenData)
def screen_data(request: Request, screen: ScreenView = Depends(current_screen)) -> ScreenData:
    sites = [site for site in request.app.state.snapshot.sites() if screen.may_see(site.id)]
    return ScreenData(screen=screen, sites=sites)


@router.get("/history/{site_id}", response_model=SiteHistory)
async def screen_history(
    request: Request, site_id: str, timeframe: Timeframe = Query("day"), screen: ScreenView = Depends(current_screen)
) -> SiteHistory:
    points = await request.app.state.history_source.history(site_id, timeframe) if screen.may_see(site_id) else None
    if points is None:
        raise HTTPException(status_code=404, detail="Onbekende locatie")
    return SiteHistory(site_id=site_id, timeframe=timeframe, points=points)


@router.get("/history/{site_id}/lines", response_model=SiteLines)
async def screen_lines(
    request: Request,
    site_id: str,
    timeframe: Timeframe = Query("day"),
    subject: list[str] = Query(..., max_length=MAX_LINES),
    screen: ScreenView = Depends(current_screen),
) -> SiteLines:
    source = request.app.state.history_source
    lines = await source.lines(site_id, timeframe, subject) if screen.may_see(site_id) else None
    if lines is None:
        raise HTTPException(status_code=404, detail="Onbekende locatie")
    return SiteLines(site_id=site_id, timeframe=timeframe, lines=lines)
