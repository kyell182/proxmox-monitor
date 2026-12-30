"""Logging in, logging out and asking who is logged in."""
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse

from auth.dependencies import SESSION_KEY, current_user
from auth.user import SessionUser

router = APIRouter(prefix="/auth")


def _login_or_404(request: Request):
    if request.app.state.login is None:
        raise HTTPException(status_code=404, detail="Inloggen is niet ingesteld")
    return request.app.state.login


@router.get("/login")
async def login(request: Request):
    return await _login_or_404(request).start(request)


@router.get("/callback")
async def callback(request: Request):
    user = await _login_or_404(request).finish(request)
    if user is None:
        raise HTTPException(status_code=403, detail="Dit account heeft geen toegang tot Proxmox Monitor")
    request.session[SESSION_KEY] = user.model_dump()
    return RedirectResponse("/")


@router.post("/logout", status_code=204)
def logout(request: Request) -> None:
    if request.app.state.login is not None:
        request.session.clear()


@router.get("/me", response_model=SessionUser)
def me(user: SessionUser = Depends(current_user)) -> SessionUser:
    return user
