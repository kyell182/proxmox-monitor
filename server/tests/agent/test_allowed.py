import asyncio
from dataclasses import replace

from actions.rules.planning import Refusal
from agent.actions.allowed import BASIC, allowed_methods
from agent.actions.executor import CommandExecutor
from agent.actions.setup import build_service
from tests.actions.test_actions import PROXMOX, service_with
from tests.actions.test_manage import Machines


def asked(tmp_path, method: str, methods: frozenset, **arguments) -> dict:
    service = service_with(Machines(), tmp_path)
    command = {"type": "call", "method": method, "arguments": arguments, "askedBy": "test"}
    return asyncio.run(CommandExecutor(service, methods).carry_out(command))


def test_more_than_small_changes_is_off_until_the_location_turns_it_on(tmp_path):
    reply = asked(tmp_path, "propose_tags", BASIC, machines=["web"], toevoegen=["les"])
    assert "ACTIONS_MANAGE=on" in reply["refusal"]


def test_what_is_turned_on_reaches_the_rules_of_the_agent(tmp_path):
    reply = asked(tmp_path, "propose_tags", allowed_methods({"ACTIONS_MANAGE"}), machines=["web"], toevoegen=["les"])
    # Past the switch: now the rights of the token at this location decide.
    assert "recht" in reply["refusal"] and "agent.env" not in reply["refusal"]


def test_a_method_nobody_listed_is_never_run(tmp_path):
    reply = asked(tmp_path, "propose", allowed_methods({"ACTIONS_MANAGE", "ACTIONS_SCRIPTS"}))
    assert "doet de agent" in reply["refusal"]


def test_the_agent_keeps_its_key_and_what_it_made(tmp_path):
    settings = replace(PROXMOX, scripts=True)
    first = build_service(settings, str(tmp_path))
    first.made.add(200, "web-01", "BC:24:11:AA:BB:CC")
    key = first.reach.script_key.public()

    again = build_service(settings, str(tmp_path))

    assert again.reach.script_key.public() == key
    assert again.made.is_this(200, "web-01", "BC:24:11:AA:BB:CC")
