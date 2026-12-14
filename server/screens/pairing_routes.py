"""What a tv without a link may do: get a code and wait for an administrator to type it."""

from fastapi import APIRouter, Header, HTTPException, Request, Response
from pydantic import BaseModel

from shared.tokens import bearer_token

router = APIRouter(prefix="/api/pair")

TOO_MANY = "Er wachten al te veel tv's op een code. Probeer het zo opnieuw."
EXPIRED = "Deze code is vervallen"


class PairingCode(BaseModel):
    code: str
    secret: str


class PairingState(BaseModel):
    """The key of the screen, once somebody coupled it."""

    token: str | None


@router.post("", response_model=PairingCode, status_code=201)
def open_pairing(request: Request, response: Response) -> PairingCode:
    opened = request.app.state.pairing_book.open()
    if opened is None:
        raise HTTPException(status_code=503, detail=TOO_MANY)
    response.headers["Cache-Control"] = "no-store"
    return PairingCode(code=opened[0], secret=opened[1])


@router.get("", response_model=PairingState)
def pairing_state(request: Request, response: Response, authorization: str | None = Header(default=None)) -> PairingState:
    tv = request.app.state.pairing_book.ask(bearer_token(authorization))
    if tv is None:
        raise HTTPException(status_code=404, detail=EXPIRED)
    response.headers["Cache-Control"] = "no-store"
    return PairingState(token=tv.token)
