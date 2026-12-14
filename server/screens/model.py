from typing import Literal

from pydantic import Field

from shared.api_model import ApiModel
from history.routes import Timeframe
from sites.model import Site

Panel = Literal["attention", "locations", "servers", "storage", "guests", "history", "map", "disks", "backups"]
# The same names as in web/src/shell/palettes.ts.
Palette = Literal["default", "graphite", "forest", "violet", "sand", "contrast", "glass-aurora", "glass-sunset"]


class ScreenInput(ApiModel):
    """What one monitor or tv shows."""

    name: str = Field(min_length=1, max_length=60)
    panels: list[Panel] = Field(min_length=1, max_length=20)
    # Empty means every location, also the ones added later.
    site_ids: list[str] = Field(default=[], max_length=100)
    # 0 puts everything on the screen at once; else one panel at a time.
    rotate_seconds: int = Field(default=0, ge=0, le=600)
    zoom_percent: int = Field(default=125, ge=80, le=250)
    theme: Literal["dark", "light"] = "dark"
    palette: Palette = "default"
    # How far back the graphs go; nobody can choose that on the screen itself.
    history_period: Timeframe = "day"


class ScreenView(ScreenInput):
    id: str
    can_copy_link: bool = False


class ScreenData(ApiModel):
    screen: ScreenView
    sites: list[Site]


class ScreenLink(ApiModel):
    token: str
