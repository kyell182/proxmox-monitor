"""The form on the web page. Only for an administrator, and it only proposes."""

from fastapi import APIRouter, Depends, HTTPException, Request

from actions.endpoints.page_header import from_our_page
from actions.form.options import Options
from actions.form.order import Order
from actions.form.recipes import Recipe, RecipeStore
from actions.rules.planning import Refusal
from auth.dependencies import require_admin
from remote.form import OWN, Place
from review.gate import Blocked

router = APIRouter(prefix="/api/create", dependencies=[Depends(require_admin)])
CHANGES = [Depends(from_our_page)]


def _recipes(request: Request) -> RecipeStore:
    return request.app.state.recipes


def _refused(error: Exception) -> HTTPException:
    return HTTPException(status_code=409, detail=str(error))


@router.get("/locations", response_model=list[Place])
async def locations(request: Request) -> list[Place]:
    return await request.app.state.form.locations()


@router.get("", response_model=Options)
async def options(request: Request, location: str = OWN) -> Options:
    try:
        return await request.app.state.form.options(location)
    except (Refusal, RuntimeError) as error:  # Proxmox or the agent does not answer.
        raise _refused(error) from error


@router.post("", status_code=201, dependencies=CHANGES)
async def propose(order: Order, request: Request, location: str = OWN) -> dict:
    try:
        return {"id": await request.app.state.form.propose(location, order)}
    except Blocked as blocked:
        points = [item.model_dump(by_alias=True) for item in blocked.rejected]
        raise HTTPException(status_code=409, detail={"rejected": points}) from blocked
    except (Refusal, RuntimeError) as error:
        raise _refused(error) from error


@router.get("/recipes", response_model=list[Recipe])
def recipes(store: RecipeStore = Depends(_recipes)) -> list[Recipe]:
    return store.all()


@router.put("/recipes/{name}", status_code=204, dependencies=CHANGES)
def keep_recipe(name: str, order: Order, store: RecipeStore = Depends(_recipes)) -> None:
    try:
        store.keep(name, order)
    except Refusal as refusal:
        raise _refused(refusal) from refusal


@router.delete("/recipes/{name}", status_code=204, dependencies=CHANGES)
def remove_recipe(name: str, store: RecipeStore = Depends(_recipes)) -> None:
    store.remove(name)
