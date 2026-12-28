"""The switch for the school functions on the settings page."""

from fastapi import APIRouter, Depends, HTTPException, Request

from actions.education.setting import EducationSetting
from auth.dependencies import require_admin
from shared.api_model import ApiModel

router = APIRouter(prefix="/api/settings/education", dependencies=[Depends(require_admin)])

OFF = "De AI-opdrachten staan uit."


class Education(ApiModel):
    exercises: bool


def _setting(request: Request) -> EducationSetting | None:
    return getattr(request.app.state, "education", None)


@router.get("", response_model=Education | None)
def read_education(setting: EducationSetting | None = Depends(_setting)) -> Education | None:
    return Education(exercises=setting.allows_exercises()) if setting else None


@router.put("", response_model=Education)
def change_education(wanted: Education, setting: EducationSetting | None = Depends(_setting)) -> Education:
    if setting is None:
        raise HTTPException(status_code=409, detail=OFF)
    setting.change(wanted.exercises)
    return wanted
