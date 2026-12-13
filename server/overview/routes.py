"""Which parts of the monitor are on, and how to turn on the others. Never a value or a secret."""

from fastapi import APIRouter, Depends, Request

from auth.dependencies import require_admin
from overview.features import Feature, features_of

router = APIRouter(prefix="/api/settings/overview", dependencies=[Depends(require_admin)])


@router.get("", response_model=list[Feature])
def overview(request: Request) -> list[Feature]:
    return features_of(request.app.state)
