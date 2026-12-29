"""How long installations took before on this server, so that the card can tell what to expect."""

from statistics import median

from shared.database import Database

SCHEMA = ("CREATE TABLE IF NOT EXISTS ai_install_times "
          "(installer TEXT NOT NULL, storage TEXT NOT NULL, seconds INTEGER NOT NULL)")
# The last few count: a new disk or a faster line shows soon.
REMEMBERED = 5


class InstallTimes:
    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def add(self, installer: str, storage: str, seconds: int) -> None:
        with self._database.connect() as connection:
            connection.execute("INSERT INTO ai_install_times VALUES (?, ?, ?)", (installer, storage, seconds))

    def typical(self, installer: str, storage: str) -> int | None:
        """The middle one of the last few, so that one odd run does not decide."""
        with self._database.connect() as connection:
            rows = connection.execute("SELECT seconds FROM ai_install_times WHERE installer = ? AND storage = ? "
                                      "ORDER BY rowid DESC LIMIT ?", (installer, storage, REMEMBERED)).fetchall()
        return int(median(row["seconds"] for row in rows)) if rows else None
