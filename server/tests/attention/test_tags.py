from alerts.planning.tracked_store import TrackedStore
from attention.rules import find_attention, find_stopped
from attention.thresholds import Thresholds
from hardware.model import Hardware
from shared.database import Database
from tests.alerts.test_alerts import Setup
from tests.attention.test_attention import guest, site


def off(name, **changes):
    return guest(name, status="stopped", **changes)


def test_a_muted_guest_never_gives_a_problem():
    quiet = site(guests=[off("lab", always_on=True, tags=["no-alerts"]), guest("full", memory=0.99, tags=["No-Alerts"])])
    assert find_attention(quiet, Thresholds()) == [] and find_stopped(quiet) == []


def test_missing_backups_skip_excused_guests_and_are_listed_per_tag():
    machines = [guest("a", tags=["3a"]), guest("b", tags=["3a"]), guest("c"), guest("d", tags=["no-backup"])]
    items = find_attention(site(guests=machines, hardware=Hardware(without_backup=["a", "b", "c", "d"])), Thresholds())
    assert [(item.title, item.tags) for item in items] == [("Zonder back-up: a, b", ["3a"]), ("Zonder back-up: c", [])]


def test_a_stopped_guest_is_not_on_the_page_without_the_tag():
    assert find_attention(site(guests=[off("lab")]), Thresholds()) == []


def test_only_a_guest_that_goes_off_is_mailed_not_one_that_already_was(tmp_path):
    setup = Setup(tmp_path, delay_minutes=0, reasons=["guest_stopped"])
    before = site(guests=[off("old"), guest("lab")])
    assert setup.check(0, before) == 0
    assert setup.check(1, site(guests=[off("old"), off("lab")])) == 1
    assert setup.sent[0]["Subject"] == "Proxmox Monitor: lab staat uit (Thuis)"
    assert setup.check(10, site(guests=[guest("old"), off("lab")])) == 1


def test_a_rule_for_a_tag_only_mails_guests_with_it(tmp_path):
    setup = Setup(tmp_path, delay_minutes=0, tags=["3A"])
    others = off("web", always_on=True)
    assert setup.check(0, site(guests=[others])) == 0
    assert setup.check(1, site(guests=[others, off("lab", always_on=True, tags=["3a"])])) == 1
    assert "lab" in setup.sent[0]["Subject"]


def test_what_was_stored_by_the_first_version_is_still_read(tmp_path):
    database = Database(tmp_path / "monitor.db")
    store = TrackedStore(database)
    old = '[{"site_id":"h","site_name":"H","reason":"node_offline","subject_id":"pve1","title":"t","advice":"a","first_seen":1,"is_mailed":true}]'
    with database.connect() as connection:
        connection.execute("INSERT INTO alert_state VALUES ('r', ?)", (old,))
    assert store.get("r").entries["h|node_offline|pve1"].is_mailed


def test_a_long_list_of_names_is_cut_off():
    from attention.backup_rules import _named

    assert _named(["a", "b", "c", "d", "e"]) == "a, b, c, d, e"
    assert _named([str(n) for n in range(14)]) == "0, 1, 2, 3 en 10 andere"
