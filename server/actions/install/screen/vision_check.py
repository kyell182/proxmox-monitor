"""Whether a model can really see, and point at what it sees: asked before a VM is made for it."""

import httpx

from actions.install.screen.answer import parse_step
from actions.install.screen.console.png import as_png
from actions.install.screen.console.rfb import Picture
from actions.install.screen.vision import Vision
from actions.rules.planning import Refusal

WIDTH, HEIGHT = 640, 400
# Left, top, right, bottom of the red square, in pixels.
SQUARE = (440, 80, 520, 160)
WHITE, RED = bytes((255, 255, 255, 0)), bytes((0, 0, 255, 0))
QUESTION = ('The picture is white with one red square. Answer with ONLY this JSON object: {"click": [x, y]} with the '
            "centre of the red square, on a scale of 0 to 1000 in both directions (0,0 is top left).")


def test_picture() -> Picture:
    left, top, right, bottom = SQUARE
    plain = WHITE * WIDTH
    marked = WHITE * left + RED * (right - left) + WHITE * (WIDTH - right)
    return Picture(WIDTH, HEIGHT, b"".join(marked if top <= row < bottom else plain for row in range(HEIGHT)))


def _hits(spot: tuple[int, int]) -> bool:
    left, top, right, bottom = SQUARE
    return left <= spot[0] * WIDTH / 1000 <= right and top <= spot[1] * HEIGHT / 1000 <= bottom


async def require_vision(vision: Vision) -> None:
    """Refusal with what is wrong, so that nothing is made for a model that cannot do the work."""
    needed = f"Kies bij ACTIONS_SCREEN_MODEL een model met vision (dat beelden kan lezen); '{vision.model}'"
    try:
        step = parse_step(await vision.ask(QUESTION, as_png(test_picture())))
    except httpx.HTTPStatusError as error:
        raise Refusal(f"{needed} gaf een fout op een proefbeeld (status {error.response.status_code}).") from error
    except (httpx.HTTPError, KeyError, IndexError, TypeError) as error:
        raise Refusal("De AI-server is niet bereikbaar of gaf een onleesbaar antwoord.") from error
    except ValueError as error:
        raise Refusal(f"{needed} gaf geen leesbaar antwoord op een proefbeeld.") from error
    if not step.click or not _hits(step.click):
        raise Refusal(f"{needed} wees op een proefbeeld de verkeerde plaats aan.")
