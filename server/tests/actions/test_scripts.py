from dataclasses import replace

import pytest

from actions.endpoints.key_routes import _containers
from actions.guest.access import GuestError
from actions.proposal.answers import Answers
from actions.rules.planning import Refusal
from actions.rules.script import clean_script
from shared.settings import load_settings
from tests.actions.test_accounts import Container, FakeAccess, run_proposal
from tests.actions.test_actions import PROXMOX
from tests.attention.test_attention import guest, site

SCRIPTS_ON = replace(PROXMOX, scripts=True)
SCRIPT = {"script": "apt-get update\r\napt-get install -y nginx", "uitleg": "Installeert een webserver."}
ANSWERS = Answers(password="heel-geheim", confirm_name="web")


def test_runs_exactly_the_shown_script_after_the_name_is_typed(tmp_path):
    proxmox, access = Container(), FakeAccess(output="klaar")
    state, done = run_proposal(tmp_path, ANSWERS, access, proxmox, SCRIPT, SCRIPTS_ON)
    assert done.confirm_name == "web" and done.script == "apt-get update\napt-get install -y nginx\n"
    assert access.done[0][1].script == done.script and done.results[0].output == "klaar"
    assert ("Volgens de AI", "Installeert een webserver.") in done.changes
    # Root keeps the typed password, and the AI does not get to read the output.
    assert proxmox.changes[0][2]["password"] == "heel-geheim" and "output" not in state["results"][0]


def test_needs_the_name(tmp_path):
    proxmox = Container()
    with pytest.raises(Refusal, match="web"):
        run_proposal(tmp_path, Answers(password="heel-geheim"), FakeAccess(), proxmox, SCRIPT, SCRIPTS_ON)
    assert proxmox.changes == []


@pytest.mark.parametrize("settings, wish", [
    (PROXMOX, SCRIPT), (SCRIPTS_ON, {**SCRIPT, "starten": False}), (SCRIPTS_ON, {"script": "x" * 9000}),
])
def test_refuses_to_propose(tmp_path, settings, wish):
    with pytest.raises(Refusal):
        run_proposal(tmp_path, ANSWERS, FakeAccess(), Container(), wish, settings)


@pytest.mark.parametrize("hidden", ["echo hi \u202e; rm -rf /", "echo \x1b[2K", "a\rb"])
def test_refuses_characters_that_could_hide_what_runs(hidden):
    with pytest.raises(Refusal):
        clean_script(hidden)


def test_stops_after_the_first_machine_that_fails(tmp_path):
    access = FakeAccess(GuestError("Het script stopte met een fout (code 1).", "E: pakket niet gevonden"))
    state, done = run_proposal(tmp_path, ANSWERS.model_copy(update={"confirm_name": "web-01"}), access, Container(), {**SCRIPT, "aantal": 3}, SCRIPTS_ON)
    assert done.state == "failed" and len(done.results) == 1
    assert done.results[0].output == "E: pakket niet gevonden" and "output" not in state["results"][0]


def test_lists_the_containers_that_can_be_opened_for_scripts():
    guests = [guest("web", id="lxc/101", kind="container", tags=["ai-scripts"]), guest("vm", id="qemu/102"),
              guest("kluis", id="lxc/103", kind="container", tags=["ai-protected"]),
              guest("db", id="lxc/100", kind="container")]
    found = _containers(site(guests=guests))
    assert [(item.vmid, item.is_open) for item in found] == [(100, False), (101, True)]
    assert _containers(None) == []


def test_scripts_are_off_unless_switched_on():
    env = {"ACTIONS_TOKEN_ID": "a@pve!b", "ACTIONS_TOKEN_SECRET": "s", "PROXMOX_URL": "https://pve:8006"}
    assert not load_settings(env).actions.scripts
    assert load_settings({**env, "ACTIONS_SCRIPTS": "on"}).actions.scripts
