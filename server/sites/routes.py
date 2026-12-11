from fastapi import APIRouter, Request

from sites.model import Site
from sites.snapshot import SiteSnapshot

router = APIRouter(prefix="/api")


@router.get("/sites", response_model=list[Site])
def list_sites(request: Request) -> list[Site]:
    snapshot: SiteSnapshot = request.app.state.snapshot
    return snapshot.sites()
