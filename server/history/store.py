import sqlite3
import threading

from history.point import HistoryPoint

MAX_POINTS = 300

_CREATE = """
CREATE TABLE IF NOT EXISTS history (
    site_id TEXT NOT NULL,
    time INTEGER NOT NULL,
    cpu REAL NOT NULL,
    memory REAL NOT NULL,
    storage REAL NOT NULL,
    download REAL NOT NULL,
    upload REAL NOT NULL,
    guests_running INTEGER NOT NULL,
    PRIMARY KEY (site_id, time)
)
"""

_QUERY = """
SELECT MIN(time), AVG(cpu), AVG(memory), AVG(storage), AVG(download), AVG(upload), CAST(ROUND(AVG(guests_running)) AS INTEGER)
FROM history WHERE site_id = ? AND time >= ?
GROUP BY (time - ?) / ? ORDER BY 1
"""


class HistoryStore:
    """The measurements of every site in a SQLite file. One connection, guarded by a lock."""

    def __init__(self, database_path: str) -> None:
        self._connection = sqlite3.connect(database_path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock, self._connection:
            self._connection.execute(_CREATE)

    def add(self, site_id: str, point: HistoryPoint) -> None:
        row = (site_id, point.time, point.cpu, point.memory, point.storage,
               point.download_bits_per_second, point.upload_bits_per_second, point.guests_running)
        with self._lock, self._connection:
            self._connection.execute("INSERT OR REPLACE INTO history VALUES (?,?,?,?,?,?,?,?)", row)

    def last_time(self, site_id: str) -> int | None:
        with self._lock:
            row = self._connection.execute("SELECT MAX(time) FROM history WHERE site_id = ?", (site_id,)).fetchone()
        return row[0]

    def since(self, site_id: str, start: int, end: int) -> list[HistoryPoint]:
        """Points from start on, averaged into at most MAX_POINTS blocks so a week stays light."""
        bucket = max(1, (end - start) // MAX_POINTS)
        with self._lock:
            rows = self._connection.execute(_QUERY, (site_id, start, start, bucket)).fetchall()
        return [HistoryPoint(time=r[0], cpu=r[1], memory=r[2], storage=r[3],
                             download_bits_per_second=r[4], upload_bits_per_second=r[5], guests_running=r[6]) for r in rows]

    def delete_before(self, time: int) -> None:
        with self._lock, self._connection:
            self._connection.execute("DELETE FROM history WHERE time < ?", (time,))

    def close(self) -> None:
        with self._lock:
            self._connection.close()
