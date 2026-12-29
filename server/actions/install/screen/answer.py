"""What the AI says it wants to do with the screen it got. Anything else than this is not done. Pure."""

import json
import re
from dataclasses import dataclass

ALLOWED_KEYS = frozenset({"up", "down", "left", "right", "ret", "tab", "shift-tab", "spc", "esc", "backspace",
                          "delete", "home", "end", "pgup", "pgdn",
                          "ctrl-alt-t"})
MAX_KEYS = 30
MAX_TEXT = 80
MAX_NOTE = 100


@dataclass(frozen=True)
class Step:
    screen: str = ""
    click: tuple[int, int] | None = None
    text: str = ""
    keys: tuple[str, ...] = ()
    wait: bool = False
    done: bool = False
    # The AI does not see how to go on.
    stuck: bool = False
    why: str = ""


def _spot(value: object) -> tuple[int, int] | None:
    if isinstance(value, list) and len(value) == 2 and all(isinstance(one, (int, float)) for one in value):
        return int(value[0]), int(value[1])
    return None


def parse_step(said: str) -> Step:
    """ValueError when there is no readable step in what was said."""
    found = re.search(r"\{.*\}", said, re.S)
    if not found:
        raise ValueError("no JSON")
    data = json.loads(found[0])
    keys = tuple(str(key) for key in data.get("keys") or [])[:MAX_KEYS]
    if unknown := [key for key in keys if key not in ALLOWED_KEYS]:
        raise ValueError(f"keys that are not allowed: {unknown}")
    return Step(screen=str(data.get("screen") or "")[:MAX_NOTE], click=_spot(data.get("click")),
                text=str(data.get("text") or "")[:MAX_TEXT], keys=keys, wait=data.get("wait") is True,
                done=data.get("done") is True, stuck=data.get("stuck") is True,
                why=str(data.get("why") or "")[:MAX_NOTE])
