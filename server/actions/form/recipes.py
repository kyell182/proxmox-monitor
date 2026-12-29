"""Filled-in forms kept under a name. An order holds no password, so a recipe never does. A number for the
first machine is not kept: it is taken after one use."""

from actions.form.order import Order
from actions.rules.planning import Refusal
from shared.api_model import ApiModel
from shared.database import Database

SCHEMA = "CREATE TABLE IF NOT EXISTS recipes (name TEXT PRIMARY KEY, body TEXT NOT NULL)"
MAX_RECIPES = 50
MAX_NAME_LENGTH = 60


class Recipe(ApiModel):
    name: str
    order: Order


class RecipeStore:
    def __init__(self, database: Database) -> None:
        self._database = database
        with database.connect() as connection:
            connection.execute(SCHEMA)

    def all(self) -> list[Recipe]:
        with self._database.connect() as connection:
            rows = connection.execute("SELECT name, body FROM recipes ORDER BY name COLLATE NOCASE").fetchall()
        return [Recipe(name=row["name"], order=Order.model_validate_json(row["body"])) for row in rows]

    def keep(self, name: str, order: Order) -> None:
        name = name.strip()
        if not name or len(name) > MAX_NAME_LENGTH or not name.isprintable():
            raise Refusal(f"Geef de voorinstelling een naam van hoogstens {MAX_NAME_LENGTH} tekens.")
        known = {recipe.name for recipe in self.all()}
        if name not in known and len(known) >= MAX_RECIPES:
            raise Refusal(f"Er zijn al {MAX_RECIPES} voorinstellingen. Verwijder er eerst een.")
        with self._database.connect() as connection:
            connection.execute("INSERT OR REPLACE INTO recipes (name, body) VALUES (?, ?)", (name, order.model_copy(update={"first_id": None}).model_dump_json()))

    def remove(self, name: str) -> None:
        with self._database.connect() as connection:
            connection.execute("DELETE FROM recipes WHERE name = ?", (name,))
