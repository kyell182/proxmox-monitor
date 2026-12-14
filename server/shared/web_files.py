from starlette.responses import Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

# The build gives everything in here a new name when it changes, so a browser may keep it.
NAMED_BY_CONTENT = "assets"


class WebFiles(StaticFiles):
    """The built web page. An installed app shows an update the next time it is opened."""

    async def get_response(self, path: str, scope: Scope) -> Response:
        response = await super().get_response(path, scope)
        if not path.startswith(NAMED_BY_CONTENT):
            # "no-cache" still keeps the file, but asks first whether it changed.
            response.headers["Cache-Control"] = "no-cache"
        return response
