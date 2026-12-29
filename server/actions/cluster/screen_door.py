"""What is needed to look at the screen of one VM."""

import ssl
from dataclasses import dataclass, field


@dataclass(frozen=True)
class ScreenDoor:
    url: str
    # Of this one connection; left out of anything that gets printed.
    password: str = field(repr=False)
    headers: dict[str, str] = field(repr=False)
    ssl: ssl.SSLContext = field(repr=False)
