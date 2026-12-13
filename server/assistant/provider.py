"""The AI model in use: the one from server/.env, else the one chosen in the browser. A change there
counts from the next question, without a restart."""

from typing import Callable

from assistant.chat_client import ChatClient
from assistant.configuration.store import AiStore
from shared.settings import AssistantSettings


class AssistantProvider:
    def __init__(self, fixed: AssistantSettings | None, store: AiStore | None,
                 connect: Callable[[AssistantSettings], ChatClient] = ChatClient) -> None:
        self.fixed = fixed
        self.store = store
        self.connect = connect
        self._client: ChatClient | None = None
        self._made_for: AssistantSettings | None = None

    def settings(self) -> AssistantSettings | None:
        return self.fixed or (self.store.settings() if self.store else None)

    async def client(self) -> ChatClient | None:
        wanted = self.settings()
        if wanted != self._made_for:
            await self.close()
            self._client = self.connect(wanted) if wanted else None
            self._made_for = wanted
        return self._client

    async def close(self) -> None:
        if self._client:
            await self._client.close()
        self._client = self._made_for = None
