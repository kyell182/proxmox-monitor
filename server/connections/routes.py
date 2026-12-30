"""The API for the connections, for administrators."""
from contextlib import contextmanager
from typing import Iterator

from fastapi import APIRouter, Depends, HTTPException, Request

from auth.dependencies import require_admin
from connections.check import check_connection
from connections.model import CheckResult, ConnectionInput, ConnectionView
from connections.service import ConnectionRejected, ConnectionService
from shared.secret_cipher import UnreadableSecretError

router = APIRouter(prefix="/api/settings/connections", dependencies=[Depends(require_admin)])

UNREADABLE = "Het bewaarde geheim is niet leesbaar met de huidige sleutel; vul het opnieuw in"


def _service(request: Request) -> ConnectionService:
    return request.app.state.connection_service


@contextmanager
def _explained() -> Iterator[None]:
    """Turns a refused change into an answer with the reason."""
    try:
        yield
    except ConnectionRejected as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except UnreadableSecretError as error:
        raise HTTPException(status_code=422, detail=UNREADABLE) from error


@router.get("", response_model=list[ConnectionView])
def list_connections(request: Request) -> list[ConnectionView]:
    return [*request.app.state.environment_connections, *_service(request).views()]


@router.post("", response_model=ConnectionView, status_code=201)
def create(request: Request, wanted: ConnectionInput) -> ConnectionView:
    with _explained():
        return _service(request).create(wanted)


@router.put("/{connection_id}", response_model=ConnectionView)
def update(request: Request, connection_id: str, wanted: ConnectionInput) -> ConnectionView:
    with _explained():
        return _service(request).update(connection_id, wanted)


@router.delete("/{connection_id}", status_code=204)
def delete(request: Request, connection_id: str) -> None:
    with _explained():
        _service(request).delete(connection_id)


@router.post("/check", response_model=CheckResult)
async def check(request: Request, wanted: ConnectionInput, connection_id: str | None = None) -> CheckResult:
    with _explained():
        settings = _service(request).settings_to_check(wanted, connection_id)
    return await check_connection(settings)
