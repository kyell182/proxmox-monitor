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


def test_login_is_off_without_issuer():
    assert load_settings({}).oidc is None


def test_login_settings_are_read_and_issuer_gets_a_slash():
    env = {"OIDC_ISSUER": "http://idp/app", "OIDC_CLIENT_ID": "id", "OIDC_CLIENT_SECRET": "s", "PUBLIC_URL": "http://localhost:8000/", "SESSION_SECRET": "x" * 32}
    oidc = load_settings(env).oidc
    assert oidc.issuer == "http://idp/app/" and oidc.public_url == "http://localhost:8000"
    assert oidc.admin_group == "monitor-admin"


def test_login_needs_its_secrets():
    with pytest.raises(ValueError, match="OIDC_CLIENT_SECRET"):
        load_settings({"OIDC_ISSUER": "http://idp/", "OIDC_CLIENT_ID": "id", "PUBLIC_URL": "http://x", "SESSION_SECRET": "x" * 32})


def test_short_session_secret_is_refused():
    env = {"OIDC_ISSUER": "http://idp/", "OIDC_CLIENT_ID": "id", "OIDC_CLIENT_SECRET": "s", "PUBLIC_URL": "http://x", "SESSION_SECRET": "short"}
    with pytest.raises(ValueError, match="SESSION_SECRET"):
        load_settings(env)
