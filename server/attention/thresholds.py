"""From which percentage memory and storage count as full."""
from pydantic import Field

from shared.api_model import ApiModel
from shared.database import Database

DEFAULT_FULL_PERCENT = 90
SCHEMA = "CREATE TABLE IF NOT EXISTS thresholds (id INTEGER PRIMARY KEY CHECK (id = 1), config TEXT NOT NULL)"


class Thresholds(ApiModel):
    """From which fill level on memory and storage are reported."""

    memory_percent: int = Field(default=DEFAULT_FULL_PERCENT, ge=50, le=100)
    storage_percent: int = Field(default=DEFAULT_FULL_PERCENT, ge=50, le=100)


class ThresholdStore:
    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def get(self) -> Thresholds:
        with self._database.connect() as connection:
            row = connection.execute("SELECT config FROM thresholds").fetchone()
        return Thresholds.model_validate_json(row["config"]) if row else Thresholds()

    def save(self, wanted: Thresholds) -> Thresholds:
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO thresholds VALUES (1, ?)", (wanted.model_dump_json(),))
        return wanted
