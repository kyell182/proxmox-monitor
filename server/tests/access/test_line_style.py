import pytest
from pydantic import ValidationError

from screens.model import ScreenInput


def test_a_screen_keeps_its_line_style():
    wanted = ScreenInput(name="Tv", panels=["map"], lineStyle={"motion": "comets", "arrival": True, "colorTo": "#ff0000"})
    kept = ScreenInput.model_validate_json(wanted.model_dump_json())
    assert (kept.line_style.motion, kept.line_style.arrival, kept.line_style.color_to) == ("comets", True, "#ff0000")


def test_a_screen_without_a_choice_has_dots():
    assert ScreenInput(name="Tv", panels=["map"]).line_style.motion == "dots"


def test_a_colour_has_to_be_a_colour():
    with pytest.raises(ValidationError):
        ScreenInput(name="Tv", panels=["map"], lineStyle={"colorTo": "url(evil)"})
