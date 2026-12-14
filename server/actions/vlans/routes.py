"""The allowed VLANs on the settings page. Only for the proposals this monitor carries out itself; an agent
keeps its own list."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import Field

from actions.rules.planning import Refusal
from actions.vlans.setting import VlanSetting
from auth.dependencies import require_admin
from shared.api_model import ApiModel
from shared.settings import HIGHEST_VLAN

router = APIRouter(prefix="/api/settings/vlans", dependencies=[Depends(require_admin)])

OFF = "De AI-opdrachten staan uit."
MOST_VLANS = 64


class AllowedVlans(ApiModel):
    vlans: list[Annotated[int, Field(ge=0, le=HIGHEST_VLAN)]] = Field(max_length=MOST_VLANS)


class VlanView(AllowedVlans):
    from_environment: bool


def _view(setting: VlanSetting) -> VlanView:
    return VlanView(vlans=setting.current(), from_environment=setting.is_fixed)


def _setting(request: Request) -> VlanSetting | None:
    return getattr(request.app.state, "vlan_setting", None)


@router.get("", response_model=VlanView | None)
def read_vlans(setting: VlanSetting | None = Depends(_setting)) -> VlanView | None:
    return _view(setting) if setting else None


@router.put("", response_model=VlanView)
def change_vlans(wanted: AllowedVlans, setting: VlanSetting | None = Depends(_setting)) -> VlanView:
    if setting is None:
        raise HTTPException(status_code=409, detail=OFF)
    try:
        setting.change(wanted.vlans)
    except Refusal as refusal:
        raise HTTPException(status_code=409, detail=str(refusal)) from refusal
    return _view(setting)
