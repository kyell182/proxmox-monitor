from typing import Literal

from pydantic import Field

from shared.api_model import ApiModel

# The same names as in web/src/map/lines/style/lineStyle.ts.
Motion = Literal["dots", "comets", "packets", "tube", "pulse", "none"]
COLOR = r"^#[0-9a-fA-F]{6}$"


class LineStyle(ApiModel):
    """How the lines of a map move on a screen."""

    motion: Motion = "dots"
    arrival: bool = False
    color_to: str | None = Field(default=None, pattern=COLOR)
    color_back: str | None = Field(default=None, pattern=COLOR)
