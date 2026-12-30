"""Serves the built web page."""
from starlette.responses import Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

# The build gives everything in here a new name when it changes, so a browser may keep it.
NAMED_BY_CONTENT = "assets"
# Addresses that are short to type and that the web page itself understands.
PAGES = {"tv"}


class WebFiles(StaticFiles):
    """The built web page. An installed app shows an update the next time it is opened."""

    async def get_response(self, path: str, scope: Scope) -> Response:
        response = await super().get_response("index.html" if path in PAGES else path, scope)
        if not path.startswith(NAMED_BY_CONTENT):
            # "no-cache" still keeps the file, but asks first whether it changed.
            response.headers["Cache-Control"] = "no-cache"
        return response
