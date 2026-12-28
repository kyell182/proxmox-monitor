"""Functions that only a school needs, such as exercises with intentional errors. Off until an administrator
turns them on. No AI tool reaches this."""

from shared.database import Database

SCHEMA = "CREATE TABLE IF NOT EXISTS education (id INTEGER PRIMARY KEY CHECK (id = 1), exercises INTEGER NOT NULL)"


class EducationSetting:
    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def allows_exercises(self) -> bool:
        with self._database.connect() as connection:
            row = connection.execute("SELECT exercises FROM education").fetchone()
        return bool(row and row["exercises"])

    def change(self, exercises: bool) -> None:
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO education VALUES (1, ?)", (int(exercises),))
