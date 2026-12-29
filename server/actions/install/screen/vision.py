"""One question with one picture to the AI server. It has no tools: all it can do is answer."""

import base64

import httpx

from shared.settings import AssistantSettings

TIMEOUT_SECONDS = 120.0
MAX_TOKENS = 4000


class Vision:
    def __init__(self, settings: AssistantSettings, model: str, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self.model = model
        headers = {"Authorization": f"Bearer {settings.key}"} if settings.key else {}
        self._http = httpx.AsyncClient(base_url=settings.url, headers=headers, timeout=TIMEOUT_SECONDS, transport=transport)

    async def ask(self, words: str, picture: bytes) -> str:
        image = "data:image/png;base64," + base64.b64encode(picture).decode()
        content = [{"type": "text", "text": words}, {"type": "image_url", "image_url": {"url": image}}]
        body = {"model": self.model, "temperature": 0, "max_tokens": MAX_TOKENS,
                "messages": [{"role": "user", "content": content}]}
        response = await self._http.post("/chat/completions", json=body)
        response.raise_for_status()
        return response.json()["choices"][0]["message"].get("content") or ""

    async def close(self) -> None:
        await self._http.aclose()
