import hashlib
import hmac
import logging
import re
import secrets
from pathlib import Path

logger = logging.getLogger(__name__)

SITE_ID = re.compile(r"[a-z0-9][a-z0-9_-]*")


def new_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Only this hash is stored, so a leaked tokens file cannot be used to report."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def format_line(site_id: str, token: str) -> str:
    if not SITE_ID.fullmatch(site_id):
        raise ValueError("A site id may only hold lowercase letters, digits, '-' and '_'")
    return f"{site_id}:{hash_token(token)}"


def parse_lines(text: str) -> dict[str, str]:
    """Reads `site_id:hash` lines (blank lines and # comments are skipped) into hash -> site id."""
    sites: dict[str, str] = {}
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        site_id, _, hashed = line.partition(":")
        if not SITE_ID.fullmatch(site_id) or not re.fullmatch(r"[0-9a-f]{64}", hashed):
            raise ValueError(f"Line {number} of the tokens file is not 'site_id:sha256-hash'")
        sites[hashed] = site_id
    return sites


class TokenRegistry:
    """Which token may report for which site. A changed file is read again, so a token is revoked
    by deleting its line, without restarting the server. A missing file means nobody may report."""

    def __init__(self, path: Path) -> None:
        self._path = path
        self._modified: float | None = None
        self._sites = self._read()

    def site_for(self, token: str) -> str | None:
        self._reload_if_changed()
        candidate = hash_token(token)
        found = None
        for stored, site_id in self._sites.items():
            if hmac.compare_digest(stored, candidate):
                found = site_id
        return found

    def _read(self) -> dict[str, str]:
        if not self._path.is_file():
            self._modified = None
            return {}
        self._modified = self._path.stat().st_mtime
        return parse_lines(self._path.read_text(encoding="utf-8"))

    def _reload_if_changed(self) -> None:
        current = self._path.stat().st_mtime if self._path.is_file() else None
        if current == self._modified:
            return
        try:
            self._sites = self._read()
        except ValueError:
            logger.exception("The tokens file is broken; keeping the previous tokens")
            self._modified = current
