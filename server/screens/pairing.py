"""Couples a tv to a screen with a short code, so that nobody has to type a link with a remote control."""

import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass

# Only codes that are waiting count, so this is no limit on the number of tvs.
# It keeps a stranger from filling the memory of the server.
MOST_WAITING = 200
CODE_DIGITS = 6
CODE_LASTS_SECONDS = 600
# A tv asks every few seconds; one that stopped asking was switched off or closed.
FORGOTTEN_AFTER_SECONDS = 30


@dataclass
class WaitingTv:
    code: str
    opened_at: float
    asked_at: float
    token: str | None = None


class PairingBook:
    """The tvs waiting to be coupled. Kept in memory: after a restart a tv simply gets a new code."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        # By a secret only that tv has: seeing the code does not give anybody the link.
        self._waiting: dict[str, WaitingTv] = {}

    def open(self) -> tuple[str, str] | None:
        """A code to show and the secret to ask with, or None when too many are waiting."""
        self._forget_old()
        if len(self._waiting) >= MOST_WAITING:
            return None
        now = self._clock()
        secret, code = secrets.token_urlsafe(32), self._free_code()
        self._waiting[secret] = WaitingTv(code, opened_at=now, asked_at=now)
        return code, secret

    def couple(self, code: str, token: str) -> bool:
        self._forget_old()
        tv = next((tv for tv in self._waiting.values() if tv.code == code and tv.token is None), None)
        if tv is None:
            return False
        tv.token = token
        return True

    def ask(self, secret: str) -> WaitingTv | None:
        """The tv behind this secret. Its key is handed out once."""
        self._forget_old()
        tv = self._waiting.get(secret)
        if tv is None:
            return None
        tv.asked_at = self._clock()
        if tv.token is not None:
            del self._waiting[secret]
        return tv

    def _free_code(self) -> str:
        taken = {tv.code for tv in self._waiting.values()}
        while True:
            code = f"{secrets.randbelow(10**CODE_DIGITS):0{CODE_DIGITS}}"
            if code not in taken:
                return code

    def _forget_old(self) -> None:
        now = self._clock()
        self._waiting = {
            secret: tv
            for secret, tv in self._waiting.items()
            if now - tv.opened_at < CODE_LASTS_SECONDS and now - tv.asked_at < FORGOTTEN_AFTER_SECONDS
        }
