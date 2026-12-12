from fastapi import HTTPException, Request

from auth.user import LOCAL_USER, SessionUser

SESSION_KEY = "user"


def current_user(request: Request) -> SessionUser:
    """The logged-in user. Without login configured everybody is the local admin."""
    if request.app.state.login is None:
        return LOCAL_USER
    stored = request.session.get(SESSION_KEY)
    if not stored:
        raise HTTPException(status_code=401, detail="Niet ingelogd")
    return SessionUser(**stored)
