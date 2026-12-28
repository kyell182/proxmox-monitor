"""The limits on the settings page. Only for the proposals this monitor carries out itself; an agent keeps its
own in agent.env."""

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import Field

from actions.limit_setting.setting import LimitSetting
from actions.rules.planning import Refusal
from auth.dependencies import require_admin
from shared.action_limits import HIGHEST, ActionLimits
from shared.api_model import ApiModel

router = APIRouter(prefix="/api/settings/limits", dependencies=[Depends(require_admin)])

OFF = "De AI-opdrachten staan uit."


class Limits(ApiModel):
    machines: int = Field(ge=1, le=HIGHEST.machines)
    memory_gb: int = Field(ge=1, le=HIGHEST.memory_gb)
    cores: int = Field(ge=1, le=HIGHEST.cores)
    disk_gb: int = Field(ge=2, le=HIGHEST.disk_gb)
    parallel: int = Field(default=1, ge=1, le=HIGHEST.parallel)


class LimitsView(Limits):
    from_environment: bool
    highest: Limits


def _view(setting: LimitSetting) -> LimitsView:
    return LimitsView(**asdict(setting.current()), from_environment=setting.is_fixed, highest=Limits(**asdict(HIGHEST)))


def _setting(request: Request) -> LimitSetting | None:
    return getattr(request.app.state, "limit_setting", None)


@router.get("", response_model=LimitsView | None)
def read_limits(setting: LimitSetting | None = Depends(_setting)) -> LimitsView | None:
    return _view(setting) if setting else None


@router.put("", response_model=LimitsView)
def change_limits(wanted: Limits, setting: LimitSetting | None = Depends(_setting)) -> LimitsView:
    if setting is None:
        raise HTTPException(status_code=409, detail=OFF)
    try:
        setting.change(ActionLimits(**wanted.model_dump()))
    except Refusal as refusal:
        raise HTTPException(status_code=409, detail=str(refusal)) from refusal
    return _view(setting)
