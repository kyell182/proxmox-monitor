import asyncio
import json
from types import SimpleNamespace
import json
from dataclasses import replace
from urllib.parse import parse_qsl

import pytest

from actions.form.order import Order
from actions.form.proposing import propose_order
from actions.install.answer_server import AnswerServer
from actions.install.boot_keys import keys_for
from actions.install.families import family_of
from actions.install.family import Answered, StaticNetwork
from actions.install.expected import duration
from actions.install.times import InstallTimes
from actions.proposal.answers import Answers
from actions.rules.planning import Refusal
from shared.database import Database
from tests.actions.test_actions import service_with
from tests.actions.test_iso_vm import Isos
from tests.actions.test_vms import SETTINGS as PROXMOX_SETTINGS, approve


ANSWERED = Answered("les-01", "jan", "$6$hash", "be", "Europe/Brussels")
UBUNTU = family_of("ubuntu-26.04.1-live-server-amd64.iso")
DEBIAN = family_of("debian-13.1.0-amd64-netinst.iso")
FEDORA = family_of("Fedora-Server-netinst-x86_64-43-1.6.iso")
ENTERPRISE = family_of("Rocky-9-latest-x86_64-minimal.iso")
ENTERPRISE_10 = family_of("Rocky-10.1-x86_64-minimal.iso")


@pytest.mark.parametrize("family", [UBUNTU, DEBIAN, FEDORA, ENTERPRISE, ENTERPRISE_10])
def test_every_boot_line_can_be_typed(family):
    for line in family.boot_lines("http://192.168.0.106:8099/0a1b2c/", ANSWERED):
        assert keys_for(line)


def test_the_family_follows_from_the_name_of_the_iso():
    assert family_of("local:iso/debian-13.1.0-amd64-netinst.iso") is DEBIAN
    assert family_of("ubuntu-26.04.1-live-server-amd64.iso") is UBUNTU
    assert family_of("ubuntu-26.04-desktop-amd64.iso") is None and family_of("Win11.iso") is None


def test_the_answers_for_debian_take_the_whole_disk_and_no_root_password():
    answers = DEBIAN.answer_files(ANSWERED)["preseed.cfg"]

    assert "d-i passwd/root-login boolean false" in answers and "d-i passwd/username string jan" in answers
    assert "d-i partman-auto/disk string /dev/sda" in answers
    assert answers.rstrip().endswith("late_command string   true")  # Without a key or address it does nothing.


def test_a_value_for_debian_cannot_add_an_answer_of_its_own():
    with pytest.raises(ValueError):
        DEBIAN.answer_files(replace(ANSWERED, username="jan\nd-i preseed/late_command string reboot"))


@pytest.mark.parametrize("hostname", ['les"', "les'; reboot", "les\n  evil: 1", "les\\"])
def test_a_value_that_could_end_a_quoted_piece_is_refused(hostname):
    with pytest.raises(ValueError):
        UBUNTU.answer_files(replace(ANSWERED, hostname=hostname))


def test_the_answers_for_ubuntu_are_yaml_with_json_inside():
    files = UBUNTU.answer_files(ANSWERED)

    header, body = files["user-data"].split("\n", 1)
    answers = json.loads(body)["autoinstall"]
    assert header == "#cloud-config" and answers["keyboard"] == {"layout": "be"}
    assert answers["identity"]["hostname"] == "les-01"


async def _get(port: int, path: str) -> bytes:
    reader, writer = await asyncio.open_connection("127.0.0.1", port)
    writer.write(f"GET {path} HTTP/1.1\r\nHost: x\r\n\r\n".encode())
    reply = await reader.read()
    writer.close()
    return reply


def test_the_answers_are_only_there_under_their_secret_address_and_until_forgotten():
    async def scenario():
        server = AnswerServer(0, "127.0.0.1")
        offer = await server.offer({"user-data": "geheim"}, "user-data")
        found = await _get(server.port, f"/{offer.token}/user-data")
        wrong = await _get(server.port, "/nope/user-data")
        server.forget(offer)
        gone = await _get(server.port, f"/{offer.token}/user-data")
        await server.close()
        return found, wrong, gone, offer.fetched.is_set()

    found, wrong, gone, fetched = asyncio.run(scenario())

    assert found.endswith(b"geheim") and fetched
    assert b"404" in wrong and b"404" in gone


ISO = "local:iso/ubuntu-26.04-live-server-amd64.iso"
SETTINGS = replace(PROXMOX_SETTINGS, install_url="http://192.168.0.106:8099")


class Installable(Isos):
    """An installer that fetches its answers as soon as the last line was typed."""

    def __init__(self) -> None:
        super().__init__()
        self.keys: list[str] = []

    def __call__(self, request):
        if request.url.path.endswith("/sendkey"):
            self.keys.append(dict(parse_qsl(request.content.decode()))["key"])
            return self.answered(None)
        if request.url.params.get("content") == "iso":
            return self.answered([{"volid": ISO, "format": "iso"}])
        return super().__call__(request)


def test_an_order_with_auto_installs_by_itself_with_the_account_of_the_person(tmp_path):
    proxmox = Installable()
    service = service_with(proxmox, tmp_path, settings=SETTINGS)
    order = Order(kind="iso", source="ubuntu", name="les", count=1, auto=True, keyboard="be")
    proposal = service.get(asyncio.run(propose_order(service, order)))
    offered = []

    async def hand_over(writer, node, vmid, answered, family):
        offered.append(answered)

    async def hashing(password):
        return "$6$hash"

    service.installs.hand_over, service.installs.hash = hand_over, hashing
    done = approve(service, proposal.id, Answers(username="jan", password="heel-geheim"))

    made = next(data for method, path, data in proxmox.changes if path == "/nodes/pve1/qemu")
    assert made["agent"] == "1" and made["ide2"] == f"{ISO},media=cdrom"
    assert offered[0].username == "jan" and offered[0].password_hash == "$6$hash"
    assert done.state == "done" and done.results[0].address


def test_only_a_known_installer_can_run_by_itself(tmp_path):
    service = service_with(Isos(), tmp_path, settings=SETTINGS)
    order = Order(kind="iso", source="windows", name="les", auto=True)

    with pytest.raises(Refusal, match="Ubuntu Server"):
        asyncio.run(propose_order(service, order))


class Recording:
    """Stands for the SSH into the installed system."""

    def __init__(self) -> None:
        self.ran: list[str] = []

    def new_key(self):
        return SimpleNamespace(export_public_key=lambda: b"ssh-ed25519 AAAAkey monitor\n")

    async def set_up(self, address, key, work) -> str:
        self.ran.append(work.script)
        return "klaar"


def test_packages_and_a_script_run_after_the_installation(tmp_path):
    service = service_with(Installable(), tmp_path, settings=replace(SETTINGS, scripts=True))
    order = Order(kind="iso", source="ubuntu", name="les", auto=True, packages=["nginx"], script="echo les")
    proposal = service.get(asyncio.run(propose_order(service, order)))
    offered = []

    async def hand_over(writer, node, vmid, answered, family):
        offered.append(answered)

    async def hashing(password):
        return "$6$hash"

    service.installs.hand_over, service.installs.hash, service.access = hand_over, hashing, Recording()
    done = approve(service, proposal.id, Answers(username="jan", password="heel-geheim", confirm_name="les"))

    assert proposal.confirm_name == "les" and "install -y nginx" in proposal.script
    assert done.state == "done", done.results
    assert service.access.ran[0].startswith("cloud-init status --wait") and "echo les" in service.access.ran[0]
    late = json.loads(UBUNTU.answer_files(offered[0])["user-data"].split("\n", 1)[1])["autoinstall"]["late-commands"]
    assert "echo 'ssh-ed25519 AAAAkey monitor' >> /target/root/.ssh/authorized_keys" in late


def test_without_scripts_turned_on_nothing_can_run_after_installing(tmp_path):
    service = service_with(Installable(), tmp_path, settings=replace(SETTINGS, scripts=False))
    order = Order(kind="iso", source="ubuntu", name="les", auto=True, script="echo les")
    with pytest.raises(Refusal, match="Scripts staan uit"):
        asyncio.run(propose_order(service, order))


def test_debian_installs_by_itself_too(tmp_path):
    class Netinst(Installable):
        def __call__(self, request):
            if request.url.params.get("content") == "iso":
                return self.answered([{"volid": "local:iso/debian-13-netinst.iso", "format": "iso"}])
            return super().__call__(request)

    service = service_with(Netinst(), tmp_path, settings=SETTINGS)
    order = Order(kind="iso", source="debian", name="les", auto=True)
    proposal = service.get(asyncio.run(propose_order(service, order)))
    used = []

    async def hand_over(writer, node, vmid, answered, family):
        used.append(family)

    async def hashing(password):
        return "$6$hash"

    service.installs.hand_over, service.installs.hash = hand_over, hashing
    done = approve(service, proposal.id, Answers(username="jan", password="heel-geheim"))

    assert done.state == "done", done.results
    assert used == [DEBIAN] and done.steps[-1] == "Debian installeren"
    assert service.times.typical("Debian", proposal.action.storage) is not None
    assert any("deb.debian.org" in warning for warning in proposal.warnings)


@pytest.mark.parametrize(("iso", "family"), [
    ("local:iso/Rocky-9-latest-x86_64-minimal.iso", ENTERPRISE), ("AlmaLinux-9.5-x86_64-dvd.iso", ENTERPRISE),
    ("Rocky-10.1-x86_64-minimal.iso", ENTERPRISE_10), ("Fedora-Server-netinst-x86_64-43-1.6.iso", FEDORA),
    ("Fedora-Workstation-Live-43.x86_64.iso", None), ("Rocky-9.5-x86_64-boot.iso", None)])
def test_the_red_hat_family_follows_from_the_name(iso, family):
    assert family_of(iso) is family


def test_the_kickstart_locks_root_takes_one_disk_and_sets_a_fixed_address():
    answered = replace(ANSWERED, public_key="ssh-ed25519 AAAA",
                       network=StaticNetwork("192.168.0.50/24", "192.168.0.1", "1.1.1.1"))
    kickstart = ENTERPRISE.answer_files(answered)["ks.cfg"]

    assert "rootpw --lock" in kickstart and "ignoredisk --only-use=sda" in kickstart and "\ncdrom\n" in f"\n{kickstart}"
    assert "--ip=192.168.0.50 --netmask=255.255.255.0 --gateway=192.168.0.1" in kickstart
    assert "authorized_keys" in kickstart and "cdrom" not in FEDORA.answer_files(ANSWERED)["ks.cfg"]


def test_a_value_for_kickstart_cannot_add_a_command_of_its_own():
    with pytest.raises(ValueError):
        ENTERPRISE.answer_files(replace(ANSWERED, username="jan\n%post"))


def test_fedora_asks_for_a_group_it_still_has():
    assert "\n@core\n" in FEDORA.answer_files(ANSWERED)["ks.cfg"]
    assert "\n@^minimal-environment\n" in ENTERPRISE.answer_files(ANSWERED)["ks.cfg"]


@pytest.mark.parametrize(("machines", "at_once", "seconds", "line"), [
    (1, 2, None, "ongeveer een kwartier (schatting, hangt af van je hardware)"),
    (3, 1, None, "ongeveer een kwartier per machine, na elkaar (schatting, hangt af van je hardware)"),
    (2, 4, 660, "ongeveer 11 min per machine, 2 tegelijk (schatting uit vorige installaties op deze opslag)")])
def test_the_estimate_says_what_it_rests_on(machines, at_once, seconds, line):
    assert duration(machines, at_once, seconds) == line


def test_the_estimate_comes_from_the_last_installations_on_the_same_storage(tmp_path):
    times = InstallTimes(Database(tmp_path / "times.db"))
    for seconds in (9000, 600, 620, 640, 660, 3000):
        times.add("Debian", "ssd", seconds)

    assert times.typical("Debian", "ssd") == 640
    assert times.typical("Debian", "hdd") is None and times.typical("Ubuntu", "ssd") is None
