"""Reading and changing the limits for full memory and storage."""
from fastapi import APIRouter, Depends, Request

from attention.thresholds import Thresholds
from auth.dependencies import require_admin

router = APIRouter(prefix="/api/settings/thresholds", dependencies=[Depends(require_admin)])


@router.get("", response_model=Thresholds)
def read(request: Request) -> Thresholds:
    return request.app.state.threshold_store.get()


@router.put("", response_model=Thresholds)
def change(request: Request, wanted: Thresholds) -> Thresholds:
    return request.app.state.threshold_store.save(wanted)
