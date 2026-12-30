"""A second look before a command or the password goes to an installed desktop: typed into a browser or a search
box, the line would leave the machine."""

import httpx

from actions.install.screen.console.png import as_png
from actions.install.screen.console.rfb import Picture

QUESTION = """Look at this screen. Is a terminal or a text console in front, ready for typing: a command prompt
or the question for a password of sudo at the last line, and no other window over it? A web browser, a search box
or a welcome window is not a terminal. Answer with only yes or no."""


async def shows_terminal(vision, picture: Picture) -> bool:
    """No answer counts as no: waiting a step costs less than typing in the wrong place."""
    try:
        said = await vision.ask(QUESTION, as_png(picture))
    except (ValueError, KeyError, IndexError, TypeError, httpx.HTTPError):
        return False
    return said.strip().lower().startswith("yes")
