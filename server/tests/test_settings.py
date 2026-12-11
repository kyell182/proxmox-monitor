import pytest

from shared.settings import load_settings


def test_defaults_to_demo():
    settings = load_settings({})
    assert settings.source == "demo" and settings.proxmox is None


def test_proxmox_needs_url_and_token():
    with pytest.raises(ValueError, match="PROXMOX_URL"):
        load_settings({"SOURCE": "proxmox"})


def test_proxmox_settings_are_read():
    env = {"SOURCE": "proxmox", "PROXMOX_URL": "https://pve:8006/", "PROXMOX_TOKEN_ID": "m@pve!d", "PROXMOX_TOKEN_SECRET": "s"}
    proxmox = load_settings(env).proxmox
    assert proxmox.url == "https://pve:8006" and proxmox.always_on_tag == "always-on"


def test_unknown_source_is_refused():
    with pytest.raises(ValueError, match="SOURCE"):
        load_settings({"SOURCE": "magic"})
