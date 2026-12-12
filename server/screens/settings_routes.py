from fastapi import APIRouter, Depends, HTTPException, Request

from auth.dependencies import require_admin
from screens.model import ScreenInput, ScreenLink, ScreenView

router = APIRouter(prefix="/api/settings/screens", dependencies=[Depends(require_admin)])

GONE = "Dit scherm bestaat niet meer"


def _found(result):
    if result is None or result is False:
        raise HTTPException(status_code=404, detail=GONE)
    return result


@router.get("", response_model=list[ScreenView])
def list_screens(request: Request) -> list[ScreenView]:
    return request.app.state.screen_store.all()


@router.post("", response_model=ScreenView, status_code=201)
def add(request: Request, wanted: ScreenInput) -> ScreenView:
    return request.app.state.screen_store.add(wanted)


@router.put("/{screen_id}", response_model=ScreenView)
def change(request: Request, screen_id: str, wanted: ScreenInput) -> ScreenView:
    return _found(request.app.state.screen_store.change(screen_id, wanted))


@router.delete("/{screen_id}", status_code=204)
def delete(request: Request, screen_id: str) -> None:
    _found(request.app.state.screen_store.delete(screen_id))


@router.post("/{screen_id}/link", response_model=ScreenLink)
def issue_link(request: Request, screen_id: str) -> ScreenLink:
    return ScreenLink(token=_found(request.app.state.screen_store.issue_link(screen_id)))
