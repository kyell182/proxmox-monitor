"""The settings for logging in, from the environment."""
from dataclasses import dataclass
from typing import Mapping

DEFAULT_ADMIN_GROUP = "monitor-admin"
DEFAULT_VIEWER_GROUP = "monitor-viewer"
MIN_SESSION_SECRET_LENGTH = 32


@dataclass(frozen=True)
class OidcSettings:
    issuer: str
    client_id: str
    client_secret: str
    admin_group: str
    viewer_group: str
    public_url: str
    session_secret: str


def _require_for_login(env: Mapping[str, str], key: str) -> str:
    value = env.get(key, "").strip()
    if not value:
        raise ValueError(f"{key} is required when OIDC_ISSUER is set")
    return value


def load_oidc(env: Mapping[str, str]) -> OidcSettings | None:
    """Login is off when no issuer is given, which is only meant for local testing."""
    issuer = env.get("OIDC_ISSUER", "").strip()
    if not issuer:
        return None
    session_secret = _require_for_login(env, "SESSION_SECRET")
    if len(session_secret) < MIN_SESSION_SECRET_LENGTH:
        raise ValueError(f"SESSION_SECRET must be at least {MIN_SESSION_SECRET_LENGTH} characters")
    return OidcSettings(
        issuer=issuer if issuer.endswith("/") else issuer + "/",
        client_id=_require_for_login(env, "OIDC_CLIENT_ID"),
        client_secret=_require_for_login(env, "OIDC_CLIENT_SECRET"),
        admin_group=env.get("OIDC_ADMIN_GROUP", DEFAULT_ADMIN_GROUP).strip(),
        viewer_group=env.get("OIDC_VIEWER_GROUP", DEFAULT_VIEWER_GROUP).strip(),
        public_url=_require_for_login(env, "PUBLIC_URL").rstrip("/"),
        session_secret=session_secret,
    )
