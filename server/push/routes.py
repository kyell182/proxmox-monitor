"""Switching push on and off and signing devices up, for administrators."""
from fastapi import APIRouter, Depends, HTTPException, Request

from auth.dependencies import require_admin
from push.model import Device, DeviceAddress, PushSwitch, PushView
from push.sender import PushFailed

router = APIRouter(prefix="/api/settings/push", dependencies=[Depends(require_admin)])


def _view(request: Request) -> PushView:
    store = request.app.state.push_store
    if not store.is_enabled():
        return PushView(is_enabled=False)
    return PushView(is_enabled=True, public_key=store.public_key(), device_count=len(store.devices()),
                    last_error=request.app.state.push_sender.last_error)


@router.get("", response_model=PushView)
def read_push(request: Request) -> PushView:
    return _view(request)


@router.put("", response_model=PushView)
def switch_push(request: Request, wanted: PushSwitch) -> PushView:
    request.app.state.push_store.switch(wanted.is_enabled)
    request.app.state.push_sender.last_error = None
    return _view(request)


@router.post("/devices", response_model=PushView)
def add_device(request: Request, device: Device) -> PushView:
    if not request.app.state.push_store.is_enabled():
        raise HTTPException(status_code=409, detail="Pushmeldingen staan uit")
    request.app.state.push_store.add(device)
    return _view(request)


@router.delete("/devices", response_model=PushView)
def remove_device(request: Request, device: DeviceAddress) -> PushView:
    request.app.state.push_store.remove(device.endpoint)
    return _view(request)


@router.post("/test", status_code=204)
async def send_test(request: Request) -> None:
    if not request.app.state.push_store.is_enabled():
        raise HTTPException(status_code=409, detail="Pushmeldingen staan uit")
    try:
        await request.app.state.push_sender.send("Proxmox Monitor", "Proefmelding: pushmeldingen werken.")
    except PushFailed as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
