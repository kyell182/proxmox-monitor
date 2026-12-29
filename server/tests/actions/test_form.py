import asyncio

import pytest

from actions.form.options import read_options
from actions.form.order import Order
from actions.form.packages import install_script
from actions.form.proposing import propose_order
from actions.proposal.answers import Answers
from actions.form.recipes import RecipeStore
from actions.rules.planning import Refusal
from shared.database import Database
from shared.settings import load_actions
from tests.actions.test_actions import FakeProxmox, service_with
from tests.actions.test_vms import SETTINGS, Images

VM = Order(kind="vm", source="debian-13-generic-amd64.qcow2", name="les", count=2, packages=["nginx", "git"])


def test_packages_are_installed_the_way_of_the_system():
    assert "apk add nginx" == install_script("alpine-3.22.tar.xz", ["nginx"])
    assert install_script("debian-13.qcow2", ["nginx", "git"]).endswith("install -y nginx git")


@pytest.mark.parametrize("name", ["-oAPT::foo", "nginx; rm -rf /", "$(id)"])
def test_a_package_name_can_never_be_a_command(name):
    with pytest.raises(Refusal):
        install_script("debian-13.qcow2", [name])


def test_a_form_only_proposes_and_shows_what_will_be_installed(tmp_path):
    proxmox = Images()
    service = service_with(proxmox, tmp_path, settings=SETTINGS)

    proposal = service.get(asyncio.run(propose_order(service, VM)))

    assert proposal.state == "waiting" and proposal.asked_by == "formulier"
    assert proposal.names == ["les-01", "les-02"]
    assert ("Pakketten", "nginx, git") in proposal.changes
    assert "install -y nginx git" in proposal.script and proposal.confirm_name == "les-01"
    assert not proxmox.changes


def test_a_copy_takes_no_packages(tmp_path):
    service = service_with(Images(), tmp_path, settings=SETTINGS)
    order = Order(kind="clone", source="linux-basis", name="kopie", packages=["nginx"])

    with pytest.raises(Refusal):
        asyncio.run(propose_order(service, order))


def test_the_form_offers_what_proxmox_has(tmp_path):
    service = service_with(Images(), tmp_path, settings=SETTINGS)

    options = asyncio.run(read_options(service.writer))

    assert [source.name for source in options.vms] == ["debian-13-generic-amd64.qcow2"]
    assert [source.name for source in options.clones] == ["linux-basis"]
    assert options.rooms[0].memory_mb and options.vm_scripts


def test_a_recipe_is_kept_changed_and_removed(tmp_path):
    store = RecipeStore(Database(tmp_path / "test.db"))
    store.keep("Webserver", VM)
    store.keep("Webserver", VM.model_copy(update={"count": 5}))

    assert [(recipe.name, recipe.order.count) for recipe in store.all()] == [("Webserver", 5)]
    store.remove("Webserver")
    assert store.all() == []


def test_an_exercise_with_errors_needs_the_school_functions(tmp_path):
    service = service_with(Images(), tmp_path, settings=SETTINGS)
    order = VM.model_copy(update={"exercise": True})

    with pytest.raises(Refusal, match="staan uit"):
        asyncio.run(propose_order(service, order))
    service.writer.allows_exercises = True
    proposal = service.get(asyncio.run(propose_order(service, order)))

    assert any(label == "Oefening" for label, _ in proposal.changes)


def test_the_school_functions_are_off_unless_env_says_on():
    env = {"ACTIONS_TOKEN_ID": "ai@pve!a", "ACTIONS_TOKEN_SECRET": "s", "PROXMOX_URL": "https://pve:8006"}
    assert not load_actions(env).exercises
    assert load_actions({**env, "ACTIONS_EXERCISES": "on"}).exercises


@pytest.mark.parametrize("nesting, shown", [(True, "nesting aan"), (False, "nesting uit")])
def test_nesting_is_on_unless_the_form_turns_it_off(tmp_path, nesting, shown):
    async def run():
        service = service_with(proxmox, tmp_path)
        order = Order(kind="container", source="debian-13", name="les", nesting=nesting)
        proposal = service.get(await propose_order(service, order))
        service.approve(proposal.id, "beheer", Answers(password="heel-geheim"))
        await service.finish()
        return proposal

    proxmox = FakeProxmox()
    proposal = asyncio.run(run())
    assert any(shown in value for _, value in proposal.changes)
    assert proxmox.changes[0][2].get("features") == ("nesting=1" if nesting else None)
