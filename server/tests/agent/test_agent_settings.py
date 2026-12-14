import pytest

from agent.settings import load_agent_settings
from shared.settings import load_settings

BASE = {
    "PROXMOX_URL": "https://pve:8006",
    "PROXMOX_TOKEN_ID": "m@pve!a",
    "PROXMOX_TOKEN_SECRET": "s",
    "PROXMOX_SITE_ID": "school",
    "MONITOR_URL": "https://monitor.example.org/",
    "AGENT_TOKEN": "t",
}


def test_settings_are_read():
    settings = load_agent_settings(BASE)
    assert settings.monitor_url == "https://monitor.example.org"
    assert settings.proxmox.site_id == "school"
    assert settings.interval_seconds == 5.0


@pytest.mark.parametrize("missing", ["MONITOR_URL", "AGENT_TOKEN", "PROXMOX_URL"])
def test_required_values_are_named(missing):
    env = {key: value for key, value in BASE.items() if key != missing}
    with pytest.raises(ValueError, match=missing):
        load_agent_settings(env)


def test_plain_http_is_refused_for_other_machines():
    with pytest.raises(ValueError, match="https"):
        load_agent_settings({**BASE, "MONITOR_URL": "http://monitor.example.org"})


@pytest.mark.parametrize("url", ["http://localhost:8000", "http://monitor.localhost", "http://127.0.0.1:8000"])
def test_plain_http_is_fine_on_this_machine(url):
    assert load_agent_settings({**BASE, "MONITOR_URL": url}).monitor_url == url


def test_the_server_can_run_without_a_source_of_its_own():
    settings = load_settings({"SOURCE": "none"})
    assert settings.proxmox is None and settings.data_dir == "data"


def test_more_addresses_of_a_cluster_become_fallbacks():
    env = {**BASE, "PROXMOX_URL": "https://a:8006/, https://b:8006"}
    proxmox = load_agent_settings(env).proxmox
    assert (proxmox.url, proxmox.fallback_urls) == ("https://a:8006", ("https://b:8006",))
