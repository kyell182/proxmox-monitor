import json
from typing import AsyncIterator

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse

from assistant.model import AssistantInfo, Question
from assistant.scope import UnknownLocation
from auth.dependencies import require_admin

# Only administrators: every question costs the AI cluster work, and maybe money.
router = APIRouter(prefix="/api/assistant", dependencies=[Depends(require_admin)])

STREAM_HEADERS = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}


async def _lines(events: AsyncIterator[dict]) -> AsyncIterator[str]:
    async for event in events:
        yield json.dumps(event, ensure_ascii=False) + "\n"


@router.get("", response_model=AssistantInfo)
async def info(request: Request) -> AssistantInfo:
    client = request.app.state.chat_client
    locations = await request.app.state.scope.locations()
    return AssistantInfo(model=client.model, models=await client.available_models(), locations=locations)


async def _chosen_model(wanted: str | None, request: Request) -> str:
    client = request.app.state.chat_client
    if wanted is None or wanted == client.model:
        return client.model
    if wanted not in await client.available_models():
        raise HTTPException(status_code=422, detail="Dit model is niet beschikbaar.")
    return wanted


@router.post("")
async def ask(question: Question, request: Request) -> StreamingResponse:
    model = await _chosen_model(question.model, request)
    if not request.app.state.question_limit.take():
        raise HTTPException(status_code=429, detail="Te veel vragen dit uur. Probeer het later opnieuw.")
    try:
        conversation = await request.app.state.scope.conversation(question.location)
    except UnknownLocation as error:
        raise HTTPException(status_code=422, detail="Deze locatie bestaat niet (meer). Ververs de pagina.") from error
    events = conversation.answer(model, question.messages)
    return StreamingResponse(_lines(events), media_type="application/x-ndjson", headers=STREAM_HEADERS)
