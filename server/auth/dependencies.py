"""Who may call what: a logged in user, an administrator or a program with a key."""
import hmac

from fastapi import Depends, HTTPException, Request

from auth.user import LOCAL_USER, SessionUser
from shared.tokens import bearer_token

SESSION_KEY = "user"


def current_user(request: Request) -> SessionUser:
    """The logged-in user. Without login configured everybody is the local admin."""
    if request.app.state.login is None:
        return LOCAL_USER
    stored = request.session.get(SESSION_KEY)
    if not stored:
        raise HTTPException(status_code=401, detail="Niet ingelogd")
    return SessionUser(**stored)


def is_read_key(authorization: str | None, key: str | None) -> bool:
    given = bearer_token(authorization)
    return bool(key) and hmac.compare_digest(given.encode("utf-8"), key.encode("utf-8"))


def require_reader(request: Request) -> None:
    """A logged-in user, or a program with the read key. Only for what merely reads the sites."""
    if not is_read_key(request.headers.get("Authorization"), request.app.state.read_key):
        current_user(request)


def require_program(request: Request) -> None:
    """A program with the key. A login does not count, so another website cannot propose through a browser."""
    if not is_read_key(request.headers.get("Authorization"), request.app.state.read_key):
        raise HTTPException(status_code=401, detail="Alleen met de leessleutel")


def require_admin(user: SessionUser = Depends(current_user)) -> SessionUser:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Alleen voor beheerders")
    return user
