from dataclasses import dataclass


@dataclass(frozen=True)
class GuestWork:
    """What has to happen inside a new container."""

    username: str = ""
    password: str = ""
    script: str = ""
