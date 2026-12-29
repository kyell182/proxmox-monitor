"""What a proposal needs to let the AI install: a model that can see, and the screen of its VM."""

from typing import Callable

from actions.cluster.proxmox_writer import ProxmoxWriter
from actions.install.screen.console.console import Console
from actions.install.screen.pilot import Ending, Pilot
from actions.install.screen.vision import Vision
from actions.install.screen.vision_check import require_vision
from actions.rules.planning import Refusal
from shared.settings import AssistantSettings


class ScreenDesk:
    def __init__(self, ai: Callable[[], AssistantSettings | None], model: str) -> None:
        # Asked every time: the AI server can be changed in the browser.
        self._ai = ai
        self.model = model

    async def vision(self) -> Vision:
        """Checked with a test picture; a Refusal when this cannot work."""
        settings = self._ai()
        if not settings:
            raise Refusal("Er is geen AI-server ingesteld (AI_URL, of Instellingen → AI).")
        vision = Vision(settings, self.model)
        try:
            await require_vision(vision)
        except Refusal:
            await vision.close()
            raise
        return vision

    async def install(self, writer: ProxmoxWriter, node: str, vmid: int, vision: Vision, instructions: str,
                      secrets: dict[str, str],
                      reported: Callable[[], bool] | None = None) -> Ending:
        pilot = Pilot(Console(writer, node, vmid), vision, instructions, secrets)
        return await pilot.run(lambda: writer.is_running(node, vmid), reported)
