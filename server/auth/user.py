"""Who is logged in, and which role the groups of that account give."""
from typing import Literal

from pydantic import BaseModel

from shared.settings import OidcSettings

Role = Literal["admin", "viewer"]


class SessionUser(BaseModel):
    """What is kept in the login cookie. The cookie is signed but readable, so nothing secret goes in."""

    username: str
    name: str
    role: Role


LOCAL_USER = SessionUser(username="local", name="Lokaal", role="admin")


def role_for(groups: list[str], settings: OidcSettings) -> Role | None:
    """The highest role the groups give, or None when the user may not use the app."""
    if settings.admin_group in groups:
        return "admin"
    if settings.viewer_group in groups:
        return "viewer"
    return None


def identify(userinfo: dict, settings: OidcSettings) -> SessionUser | None:
    role = role_for(userinfo.get("groups", []), settings)
    if role is None:
        return None
    username = userinfo.get("preferred_username") or userinfo["sub"]
    return SessionUser(username=username, name=userinfo.get("name") or username, role=role)
