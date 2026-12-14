"""A layout somebody arranged: pages with blocks on a grid that fills the screen."""

from typing import Annotated, Literal

from pydantic import Field, model_validator

from history.routes import Timeframe
from shared.api_model import ApiModel

GRID_COLUMNS = 96
GRID_ROWS = 48
# Layouts from before the fine grid were on 12 by 8, with a text size of 100 for every block.
COARSE_TO_FINE = {"x": 8, "w": 8, "y": 6, "h": 6}

BlockKind = Literal[
    "attention", "locations", "servers", "storage", "guests", "history", "map", "disks", "backups", "text", "clock"
]
Metric = Literal["cpu", "memory", "storage", "traffic"]


class MapRegion(ApiModel):
    """The part of a map zoomed in on: its middle and its width, in map units."""

    cx: float = Field(ge=-100_000, le=100_000)
    cy: float = Field(ge=-100_000, le=100_000)
    width: float = Field(gt=0, le=200_000)


class MapPosition(ApiModel):
    """Where a box of a map was put, in map units."""

    x: float = Field(ge=-100_000, le=100_000)
    y: float = Field(ge=-100_000, le=100_000)


BoxId = Annotated[str, Field(min_length=1, max_length=200)]


class Block(ApiModel):
    id: str = Field(min_length=1, max_length=20)
    kind: BlockKind
    x: int = Field(ge=0, lt=GRID_COLUMNS)
    y: int = Field(ge=0, lt=GRID_ROWS)
    w: int = Field(ge=1, le=GRID_COLUMNS)
    h: int = Field(ge=1, le=GRID_ROWS)
    # Empty means every location, for the blocks that can show more than one.
    site_id: str = Field(default="", max_length=64)
    # The machines of a table or map: those picked or carrying one of the tags; both empty means all.
    guest_ids: list[str] = Field(default=[], max_length=200)
    guest_tags: list[str] = Field(default=[], max_length=50)
    metric: Metric = "cpu"
    period: Timeframe = "day"
    # Text size in percent; 0 follows the size of the block.
    scale: int = Field(default=0, ge=0, le=250)
    text: str = Field(default="", max_length=200)
    region: MapRegion | None = None
    # The boxes of a map that were moved by hand; missing leaves them where the map puts them.
    positions: dict[BoxId, MapPosition] | None = Field(default=None, max_length=1000)

    @model_validator(mode="after")
    def fits_the_grid(self) -> "Block":
        if self.x + self.w > GRID_COLUMNS or self.y + self.h > GRID_ROWS:
            raise ValueError("Een blok valt buiten het scherm")
        return self


def _refined(block: object) -> object:
    if not isinstance(block, dict):
        return block
    cells = {key: block[key] * times for key, times in COARSE_TO_FINE.items() if isinstance(block.get(key), int)}
    scale = 0 if block.get("scale") == 100 else block.get("scale", 0)
    return {**block, **cells, "scale": scale}


class ScreenPage(ApiModel):
    columns: int = Field(default=GRID_COLUMNS, ge=GRID_COLUMNS, le=GRID_COLUMNS)
    blocks: list[Block] = Field(default=[], max_length=24)

    @model_validator(mode="before")
    @classmethod
    def from_the_coarse_grid(cls, data: object) -> object:
        if not isinstance(data, dict) or "columns" in data:
            return data
        return {**data, "columns": GRID_COLUMNS, "blocks": [_refined(block) for block in data.get("blocks", [])]}
