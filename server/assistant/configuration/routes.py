"""The AI model behind the assistant, set on the settings page."""

from fastapi import APIRouter, Depends, HTTPException, Request

from assistant.chat_client import ChatError, Reply
from assistant.configuration.model import AiInput, AiView
from assistant.configuration.store import AiRejected
from assistant.provider import AssistantProvider
from auth.dependencies import require_admin
from shared.settings import AssistantSettings

router = APIRouter(prefix="/api/settings/ai", dependencies=[Depends(require_admin)])

FIXED = "Het AI-model staat in server/.env (AI_URL). Haal het daar weg om het hier in te stellen."
# The assistant needs a model that takes tools, so the test sends one along.
TEST_TOOL = {"type": "function", "function": {"name": "niets", "description": "Doet niets.",
                                             "parameters": {"type": "object", "properties": {}}}}
TEST_QUESTION = [{"role": "user", "content": "Antwoord met alleen: ok"}]


def _provider(request: Request) -> AssistantProvider:
    return request.app.state.assistant


def _changeable(provider: AssistantProvider = Depends(_provider)) -> AssistantProvider:
    if provider.fixed:
        raise HTTPException(status_code=409, detail=FIXED)
    return provider


@router.get("", response_model=AiView | None)
def read_ai(provider: AssistantProvider = Depends(_provider)) -> AiView | None:
    fixed = provider.fixed
    if fixed:
        return AiView(url=fixed.url, model=fixed.model, has_key=bool(fixed.key), from_environment=True)
    return provider.store.view()


@router.put("", response_model=AiView)
def change_ai(wanted: AiInput, provider: AssistantProvider = Depends(_changeable)) -> AiView:
    try:
        provider.store.save(wanted)
    except AiRejected as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return provider.store.view()


@router.delete("", status_code=204)
def delete_ai(provider: AssistantProvider = Depends(_changeable)) -> None:
    provider.store.delete()


async def _try(provider: AssistantProvider, settings: AssistantSettings) -> None:
    client = provider.connect(settings)
    try:
        async for _ in client.stream(settings.model, TEST_QUESTION, [TEST_TOOL], Reply()):
            pass
    finally:
        await client.close()


@router.post("/test", status_code=204)
async def test_ai(wanted: AiInput, provider: AssistantProvider = Depends(_provider)) -> None:
    try:
        await _try(provider, provider.fixed or provider.store.resolve(wanted))
    except (AiRejected, ChatError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
