"""Login through an OpenID Connect provider such as Authentik."""
from authlib.integrations.starlette_client import OAuth
from fastapi import Request
from fastapi.responses import RedirectResponse

from auth.user import SessionUser, identify
from shared.settings import OidcSettings

PROVIDER = "authentik"
SCOPES = "openid profile email"


class OidcLogin:
    """The login with an OpenID Connect provider. authlib checks state, nonce, signature, issuer and expiry."""

    def __init__(self, settings: OidcSettings) -> None:
        self._settings = settings
        self._oauth = OAuth()
        self._oauth.register(
            name=PROVIDER,
            server_metadata_url=f"{settings.issuer}.well-known/openid-configuration",
            client_id=settings.client_id,
            client_secret=settings.client_secret,
            client_kwargs={"scope": SCOPES, "code_challenge_method": "S256"},
        )

    @property
    def _client(self):
        return getattr(self._oauth, PROVIDER)

    async def start(self, request: Request) -> RedirectResponse:
        return await self._client.authorize_redirect(request, f"{self._settings.public_url}/auth/callback")

    async def finish(self, request: Request) -> SessionUser | None:
        token = await self._client.authorize_access_token(request)
        return identify(token["userinfo"], self._settings)
