"""Keeps the alert rules."""
import secrets

from alerts.model import RED_REASONS, AlertRule, AlertRuleInput
from shared.database import Database

SCHEMA = "CREATE TABLE IF NOT EXISTS alert_rules (id TEXT PRIMARY KEY, config TEXT NOT NULL)"
EXISTS = "SELECT 1 FROM sqlite_master WHERE name = 'alert_rules'"
# Ready to use once someone fills in who gets it.
STARTER = AlertRuleInput(name="Ernstige problemen", reasons=RED_REASONS)


def _rule(rule_id: str, config: str) -> AlertRule:
    return AlertRule(id=rule_id, **AlertRuleInput.model_validate_json(config).model_dump())


class RuleStore:
    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            is_new = connection.execute(EXISTS).fetchone() is None
            connection.execute(SCHEMA)
        if is_new:
            self.add(STARTER)

    def all(self) -> list[AlertRule]:
        with self._database.connect() as connection:
            rows = connection.execute("SELECT id, config FROM alert_rules").fetchall()
        return sorted((_rule(row["id"], row["config"]) for row in rows), key=lambda rule: rule.name.lower())

    def add(self, wanted: AlertRuleInput) -> AlertRule:
        rule_id = secrets.token_hex(4)
        with self._database.connect() as connection:
            connection.execute("INSERT INTO alert_rules VALUES (?, ?)", (rule_id, wanted.model_dump_json()))
        return _rule(rule_id, wanted.model_dump_json())

    def change(self, rule_id: str, wanted: AlertRuleInput) -> AlertRule | None:
        config = wanted.model_dump_json()
        with self._database.connect() as connection:
            changed = connection.execute("UPDATE alert_rules SET config = ? WHERE id = ?", (config, rule_id)).rowcount
        return _rule(rule_id, config) if changed else None

    def delete(self, rule_id: str) -> bool:
        with self._database.connect() as connection:
            return connection.execute("DELETE FROM alert_rules WHERE id = ?", (rule_id,)).rowcount > 0
