"""Managing the screens and pairing a tv, for administrators."""
from fastapi import APIRouter, Depends, HTTPException, Request, Response

from auth.dependencies import require_admin
from screens.model import ScreenInput, ScreenLink, ScreenView, ShownCode

router = APIRouter(prefix="/api/settings/screens", dependencies=[Depends(require_admin)])

GONE = "Dit scherm bestaat niet meer"
NO_COPY = "Deze link is niet te kopiëren. Maak één keer een nieuwe link."
UNKNOWN_CODE = "Deze code klopt niet of is vervallen. Kijk welke code de tv nu toont."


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


@router.get("/{screen_id}/link", response_model=ScreenLink)
def current_link(request: Request, response: Response, screen_id: str) -> ScreenLink:
    token = _kept_link(request, screen_id)
    response.headers["Cache-Control"] = "no-store"
    return ScreenLink(token=token)


@router.post("/{screen_id}/pair", status_code=204)
def pair(request: Request, screen_id: str, shown: ShownCode) -> None:
    """Gives the tv showing this code the link of the screen."""
    if not request.app.state.pairing_book.couple(shown.code, _kept_link(request, screen_id)):
        raise HTTPException(status_code=404, detail=UNKNOWN_CODE)


def _kept_link(request: Request, screen_id: str) -> str:
    token = request.app.state.screen_store.current_link(screen_id)
    if token is None:
        raise HTTPException(status_code=404, detail=NO_COPY)
    return token
