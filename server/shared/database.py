"""Access to the database of the monitor."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


class Database:
    """The one SQLite file in which the settings made in the browser are kept."""

    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._path = path

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """A connection per use, committed when the block ends without an error."""
        connection = sqlite3.connect(self._path)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()
