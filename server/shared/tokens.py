"""Keys for things that cannot log in through a browser: agents and screens."""

import hashlib
import secrets

BEARER = "bearer "


def new_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Only this hash is stored, so a leaked database gives no usable token."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def bearer_token(authorization: str | None) -> str:
    """The token from an `Authorization: Bearer ...` header, or an empty text."""
    if authorization and authorization.lower().startswith(BEARER):
        return authorization[len(BEARER):].strip()
    return ""
