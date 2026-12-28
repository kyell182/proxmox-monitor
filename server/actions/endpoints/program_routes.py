"""Proposing for programs without MCP, such as a workflow. As on MCP there is nothing here that approves."""

from typing import Any, Awaitable

from fastapi import APIRouter, Depends, HTTPException, Request

from actions.ai_tools import AiActions
from actions.kinds.backup import BackupWish, plan_backup
from actions.kinds.change import ChangeWish, plan_change
from actions.kinds.clone import CloneWish, plan_clone
from actions.kinds.container import ContainerWish, plan_container
from actions.kinds.delete import DeleteWish
from actions.kinds.disk import DiskWish, plan_disk
from actions.kinds.existing_script import ExistingScriptWish
from actions.kinds.power import PowerWish, plan_power
from actions.kinds.rollback import RollbackWish, plan_rollback
from actions.kinds.snapshot import SnapshotWish, plan_snapshot
from actions.kinds.tags import TagsWish, plan_tags
from actions.kinds.vlan import VlanWish, plan_vlan
from actions.kinds.vm import VmWish, plan_vm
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


@router.post("/copies", status_code=201)
async def copies(wish: CloneWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_clone))


@router.post("/containers", status_code=201)
async def containers(wish: ContainerWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_container))


@router.post("/vms", status_code=201)
async def vms(wish: VmWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_vm))


@router.post("/power", status_code=201)
async def power(wish: PowerWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_power))


@router.post("/change", status_code=201)
async def change(wish: ChangeWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_change))


@router.post("/delete", status_code=201)
async def delete(wish: DeleteWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose_delete(wish.machines))


@router.post("/tags", status_code=201)
async def tags(wish: TagsWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_tags))


@router.post("/vlan", status_code=201)
async def vlan(wish: VlanWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_vlan))


@router.post("/snapshot", status_code=201)
async def snapshot(wish: SnapshotWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_snapshot))


@router.post("/backup", status_code=201)
async def backup(wish: BackupWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_backup))


@router.get("/snapshots/{machine}")
async def snapshots(machine: str, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.snapshots(machine))


@router.post("/disk", status_code=201)
async def disk(wish: DiskWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_disk))


@router.post("/rollback", status_code=201)
async def rollback(wish: RollbackWish, actions: AiActions = Depends(_actions)) -> dict:
    return await _answer(actions.propose(wish, plan_rollback))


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
