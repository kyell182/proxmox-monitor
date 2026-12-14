"""A layout somebody arranged: pages with blocks on a grid that fills the screen."""

from typing import Literal

from pydantic import Field, model_validator

from history.routes import Timeframe
from shared.api_model import ApiModel

GRID_COLUMNS = 12
GRID_ROWS = 8

BlockKind = Literal[
    "attention", "locations", "servers", "storage", "guests", "history", "map", "disks", "backups", "text", "clock"
]
Metric = Literal["cpu", "memory", "storage", "traffic"]


class MapRegion(ApiModel):
    """The part of a map zoomed in on: its middle and its width, in map units."""

    cx: float = Field(ge=-100_000, le=100_000)
    cy: float = Field(ge=-100_000, le=100_000)
    width: float = Field(gt=0, le=200_000)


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
    scale: int = Field(default=100, ge=50, le=250)
    text: str = Field(default="", max_length=200)
    region: MapRegion | None = None

    @model_validator(mode="after")
    def fits_the_grid(self) -> "Block":
        if self.x + self.w > GRID_COLUMNS or self.y + self.h > GRID_ROWS:
            raise ValueError("Een blok valt buiten het scherm")
        return self


class ScreenPage(ApiModel):
    blocks: list[Block] = Field(default=[], max_length=24)
