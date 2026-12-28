"""Talks to an OpenAI-compatible chat API, such as LiteLLM, vLLM or Ollama."""

import json
import logging
from dataclasses import dataclass, field
from typing import AsyncIterator

import httpx

from assistant.tool_markup import calls_in
from shared.settings import AssistantSettings

# Between two pieces of the answer; a model that is silent longer is stuck.
TIMEOUT_SECONDS = 60.0
DATA_PREFIX = "data:"
END_OF_STREAM = "[DONE]"
# Models that cannot chat; a gateway lists them next to the others.
OTHER_KINDS = ("embed", "whisper", "tts", "rerank")
# Of what the AI server says went wrong; enough to recognise it.
REASON_LENGTH = 300
log = logging.getLogger(__name__)


class ChatError(Exception):
    """Why the model gave no answer, in words for the user."""


@dataclass
class ToolCall:
    id: str = ""
    name: str = ""
    arguments: str = ""


@dataclass
class Reply:
    """One reply of the model, filled while it streams in."""

    text: str = ""
    thinking: str = ""
    tool_calls: dict[int, ToolCall] = field(default_factory=dict)

    def add(self, delta: dict) -> str:
        """Takes in one piece and returns the new text in it."""
        for piece in delta.get("tool_calls") or []:
            call = self.tool_calls.setdefault(piece.get("index", 0), ToolCall())
            function = piece.get("function") or {}
            call.id = piece.get("id") or call.id
            call.name = function.get("name") or call.name
            call.arguments += function.get("arguments") or ""
        self.thinking += delta.get("reasoning_content") or ""
        text = delta.get("content") or ""
        self.text += text
        return text

    def recover_tool_calls(self) -> None:
        """For a reply with nothing in it: the calls may be written in the thinking."""
        if self.text.strip() or self.tool_calls:
            return
        for index, (name, arguments) in enumerate(calls_in(self.thinking)):
            self.tool_calls[index] = ToolCall(f"recovered-{index}", name, arguments)


def _refusal(response: httpx.Response) -> str:
    if response.is_redirect:
        return "AI_URL stuurt door naar een aanmeldpagina. Gebruik het adres van de API, niet dat van de beheerpagina."
    return f"Het AI-model weigerde de vraag (HTTP {response.status_code})."


def _broken_off(error: object) -> ChatError:
    """The reason comes from the AI server. Only an administrator talks to the assistant, so it may be shown."""
    said = error.get("message") if isinstance(error, dict) else error
    reason = " ".join(str(said or "").split())[:REASON_LENGTH]
    log.warning("The AI server broke off an answer: %s", reason or "no reason given")
    message = "Het AI-model brak het antwoord af. Stel de vraag opnieuw."
    return ChatError(f"{message} De AI-server meldt: {reason}" if reason else message)


async def _deltas(response: httpx.Response) -> AsyncIterator[dict]:
    async for line in response.aiter_lines():
        if not line.startswith(DATA_PREFIX):
            continue
        data = line.removeprefix(DATA_PREFIX).strip()
        if data == END_OF_STREAM:
            return
        chunk = json.loads(data)
        # A gateway reports trouble halfway as part of the stream.
        if "error" in chunk:
            raise _broken_off(chunk["error"])
        for choice in chunk.get("choices") or []:
            yield choice.get("delta") or {}


class ChatClient:
    def __init__(self, settings: AssistantSettings, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.model = settings.model
        headers = {"Authorization": f"Bearer {settings.key}"} if settings.key else {}
        self._http = httpx.AsyncClient(base_url=settings.url, headers=headers, timeout=TIMEOUT_SECONDS, transport=transport)

    async def available_models(self) -> list[str]:
        """What the key may use, the configured model first. Only that one when the list cannot be read."""
        try:
            response = await self._http.get("/models")
            response.raise_for_status()
            names = [entry["id"] for entry in response.json()["data"]]
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            return [self.model]
        others = sorted(name for name in names if name != self.model and not any(kind in name.lower() for kind in OTHER_KINDS))
        return [self.model, *others]

    async def stream(self, model: str, messages: list[dict], tools: list[dict], reply: Reply) -> AsyncIterator[str]:
        """Yields the text as it arrives; the whole reply, with any tool calls, ends up in `reply`."""
        # Some servers refuse an empty list of tools.
        body = {"model": model, "messages": messages, "stream": True} | ({"tools": tools} if tools else {})
        try:
            async with self._http.stream("POST", "/chat/completions", json=body) as response:
                response.raise_for_status()
                async for delta in _deltas(response):
                    text = reply.add(delta)
                    if text:
                        yield text
        except httpx.HTTPStatusError as error:
            raise ChatError(_refusal(error.response)) from error
        except (httpx.HTTPError, ValueError) as error:
            raise ChatError("Het AI-model is niet bereikbaar of gaf een onleesbaar antwoord.") from error

    async def close(self) -> None:
        await self._http.aclose()
