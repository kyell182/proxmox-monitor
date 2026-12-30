"""The API with the current state, once or as a stream."""
from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse

from auth.dependencies import current_user, require_reader
from sites.model import Site
from sites.snapshot import SiteSnapshot
from sites.stream import site_events

router = APIRouter(prefix="/api")

STREAM_HEADERS = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}


@router.get("/sites", response_model=list[Site], dependencies=[Depends(require_reader)])
def list_sites(request: Request) -> list[Site]:
    snapshot: SiteSnapshot = request.app.state.snapshot
    return snapshot.sites()


@router.get("/stream", dependencies=[Depends(current_user)])
def stream_sites(request: Request) -> StreamingResponse:
    snapshot: SiteSnapshot = request.app.state.snapshot
    events = site_events(snapshot, request.is_disconnected)
    return StreamingResponse(events, media_type="text/event-stream", headers=STREAM_HEADERS)
