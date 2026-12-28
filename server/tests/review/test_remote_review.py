import asyncio

import pytest

from actions.rules.planning import Refusal
from tests.agent.test_remote import Location
from tests.review.test_review import Judge


def test_what_is_rejected_for_a_location_with_an_agent_is_withdrawn_there_too(tmp_path):
    async def run():
        async with Location(tmp_path) as school:
            setting = school.app.state.review_gate.setting
            setting.is_on, setting.max_attempts = lambda: True, lambda: 3
            judge = Judge("afgekeurd")

            async def client():
                return judge, "slim"

            setting.client = client
            with pytest.raises(Refusal, match="Afgekeurd door de controle"):
                await school.ai.propose_power(machines=["web"], actie="afsluiten")
            [blocked] = school.remote.recent()
            return blocked, [proposal.state for proposal in school.service.recent()], school.proxmox.changes

    blocked, on_the_agent, changes = asyncio.run(run())
    assert blocked.state == "blocked" and on_the_agent == ["rejected"] and changes == []
