"""What a screen shows and how it looks."""
from typing import Literal

from pydantic import Field, model_validator

from shared.api_model import ApiModel
from history.routes import Timeframe
from screens.blocks import ScreenPage
from screens.line_style import LineStyle
from sites.model import Site

Panel = Literal["attention", "locations", "servers", "storage", "guests", "history", "map", "disks", "backups"]
# The same names as in web/src/shell/palettes.ts.
Palette = Literal["default", "graphite", "forest", "violet", "sand", "contrast", "glass-aurora", "glass-sunset"]


# The same keys as in web/src/screens/grid/canvas.ts.
Canvas = Literal["1920x1080", "3840x2160", "1280x720", "2560x1440", "1920x1200", "3440x1440", "1080x1920"]


class ScreenInput(ApiModel):
    """What one monitor or tv shows."""

    name: str = Field(min_length=1, max_length=60)
    panels: list[Panel] = Field(default=[], max_length=20)
    # Empty means every location, also the ones added later.
    site_ids: list[str] = Field(default=[], max_length=100)
    # 0 puts everything on the screen at once; else one panel at a time.
    rotate_seconds: int = Field(default=0, ge=0, le=600)
    zoom_percent: int = Field(default=125, ge=80, le=250)
    theme: Literal["dark", "light"] = "dark"
    canvas: Canvas = "1920x1080"
    # "2 van 3" in a corner and under a long list.
    show_page_number: bool = True
    # Kept free around the picture, for a tv that cuts off its edges.
    margin_percent: int = Field(default=0, ge=0, le=10)
    palette: Palette = "default"
    line_style: LineStyle = LineStyle()
    # How far back the graphs go; nobody can choose that on the screen itself.
    history_period: Timeframe = "day"
    # Arranged by hand; empty means the panels above are laid out by themselves.
    pages: list[ScreenPage] = Field(default=[], max_length=10)

    @model_validator(mode="after")
    def shows_something(self) -> "ScreenInput":
        if not self.panels and not any(page.blocks for page in self.pages):
            raise ValueError("Kies minstens één onderdeel")
        return self

    def may_see(self, site_id: str) -> bool:
        """Whether the link of this screen may read that location."""
        if not self.pages:
            return not self.site_ids or site_id in self.site_ids
        shown = [block for page in self.pages for block in page.blocks if block.kind not in ("text", "clock")]
        return any(block.site_id in ("", site_id) for block in shown)


class ScreenView(ScreenInput):
    id: str
    can_copy_link: bool = False


class ScreenData(ApiModel):
    screen: ScreenView
    sites: list[Site]


class ScreenLink(ApiModel):
    token: str


class ShownCode(ApiModel):
    """The code a tv shows, typed in by an administrator."""

    code: str = Field(pattern=r"^[0-9]{6}$")
