import asyncio

import httpx
import pytest

from actions.form.order import Order
from actions.form.proposing import propose_order
from actions.proposal.answers import Answers
from actions.rules.fixed_address import WARNING, FixedAddress, assign, require_free
from actions.rules.planning import Refusal
from tests.actions.test_actions import FakeProxmox, service_with
from tests.actions.test_vms import approve

NAMES = ["les-01", "les-02", "les-03"]


def fixed(ip="192.168.0.50/24", gateway="192.168.0.1", dns=""):
    return FixedAddress(ip=ip, gateway=gateway, dns=dns)


def test_the_addresses_count_up_from_the_first():
    given = assign(fixed(), NAMES)

    assert list(given.by_name.values()) == ["192.168.0.50/24", "192.168.0.51/24", "192.168.0.52/24"]
    assert given.interface("les-02") == "ip=192.168.0.51/24,gw=192.168.0.1"


@pytest.mark.parametrize("wish", [fixed(ip="192.168.0.50"), fixed(ip="geen"), fixed(ip="192.168.0.254/24"),
                                  fixed(gateway="10.0.0.1"), fixed(gateway="192.168.0.51"), fixed(dns="nergens"),
                                  fixed(ip="192.168.0.0/24")])
def test_an_address_that_cannot_work_is_refused(wish):
    with pytest.raises(Refusal):
        assign(wish, NAMES)


def test_an_address_of_a_known_machine_is_refused():
    with pytest.raises(Refusal, match="al van web"):
        require_free(assign(fixed(), NAMES), {"192.168.0.51": "web"})


def test_the_containers_get_their_addresses_and_the_card_warns(tmp_path):
    proxmox = FakeProxmox()
    service = service_with(proxmox, tmp_path)
    order = Order(kind="container", source="debian-13", name="les", count=2, fixed_address=fixed(dns="1.1.1.1"))
    proposal = service.get(asyncio.run(propose_order(service, order)))

    assert WARNING in proposal.warnings
    assert any("les-02 192.168.0.51/24" in value for _, value in proposal.changes)

    approve(service, proposal.id, Answers(password="heel-geheim"))
    made = [data for _, path, data in proxmox.changes if path.endswith("/lxc")]
    assert [data["net0"].split(",")[2] for data in made] == ["ip=192.168.0.50/24", "ip=192.168.0.51/24"]
    assert made[0]["nameserver"] == "1.1.1.1"


def test_a_taken_address_cannot_be_proposed(tmp_path):
    class Taken(FakeProxmox):
        def __call__(self, request):
            if request.url.path.endswith("/nodes/pve1/network"):
                return httpx.Response(200, json={"data": [{"iface": "vmbr0", "address": "192.168.0.50"}]})
            return super().__call__(request)

    service = service_with(Taken(), tmp_path)
    order = Order(kind="container", source="debian-13", name="les", fixed_address=fixed())

    with pytest.raises(Refusal, match="al van de server"):
        asyncio.run(propose_order(service, order))
