"""Proposing for programs without MCP, such as a workflow. As on MCP there is nothing here that approves."""

from typing import Any, Awaitable

from fastapi import APIRouter, Depends, HTTPException, Request

from actions.ai_tools import AiActions
from actions.kinds.adjusting.delete import DeleteWish
from actions.kinds.upkeep.existing_script import ExistingScriptWish
from actions.kinds.registry import KINDS, Kind
from actions.monitor.alert_rule import RuleWish
from actions.monitor.thresholds import ThresholdWish
from actions.rules.planning import Refusal
from auth.dependencies import require_program

router = APIRouter(prefix="/api/propose", dependencies=[Depends(require_program)])


def _actions(request: Request) -> AiActions:
    return AiActions(request.app.state.actions, "API")


async def _answer(call: Awaitable[Any]) -> Any:
    try:
        return await call
    except (Refusal, RuntimeError) as error:
        raise HTTPException(status_code=409, detail=str(error)) from error


@router.get("/templates")
async def templates(actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.templates())


@router.get("/machines")
async def machines(actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.machines())


@router.get("/status/{proposal_id}")
async def status(proposal_id: str, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.state(proposal_id))


def _add_route(kind: Kind) -> None:
    async def propose(wish: kind.wish, actions: AiActions = Depends(_actions)) -> dict:
        return await _answer(actions.propose(wish, kind.plan))

    router.add_api_route(f"/{kind.path}", propose, methods=["POST"], status_code=201, name=f"propose_{kind.path}")


for _kind in KINDS:
    if _kind.path:
        _add_route(_kind)


@router.post("/delete", status_code=201)
async def delete(wish: DeleteWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose_delete(wish.machines))


@router.get("/snapshots/{machine}")
async def snapshots(machine: str, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.snapshots(machine))


@router.post("/script", status_code=201)
async def script(wish: ExistingScriptWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, actions.plan_script))


@router.get("/rules")
async def rules(actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.monitor.overview())


@router.post("/rule", status_code=201)
async def rule(wish: RuleWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.monitor.propose(wish))


@router.post("/thresholds", status_code=201)
async def thresholds(wish: ThresholdWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.monitor.propose(wish))
