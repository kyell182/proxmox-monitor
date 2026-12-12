import pytest

from shared.database import Database
from reports.token_store import TokenStore, hash_token
from shared.secret_cipher import SecretCipher, UnreadableSecretError, load_or_create_key


def test_a_secret_can_only_be_read_with_the_same_key(tmp_path):
    key = load_or_create_key(tmp_path / "keys" / "secret.key")
    encrypted = SecretCipher(key).encrypt("geheim")
    assert "geheim" not in encrypted
    assert SecretCipher(load_or_create_key(tmp_path / "keys" / "secret.key")).decrypt(encrypted) == "geheim"
    with pytest.raises(UnreadableSecretError):
        SecretCipher("x" * 40).decrypt(encrypted)


def test_a_short_key_is_refused():
    with pytest.raises(ValueError):
        SecretCipher("short")


def test_only_the_hash_of_an_agent_token_is_kept(tmp_path):
    store = TokenStore(Database(tmp_path / "monitor.db"))
    token = store.create("school")
    stored = (tmp_path / "monitor.db").read_bytes()
    assert token.encode() not in stored and hash_token(token).encode() in stored
    assert store.site_for(token) == "school"
    assert store.site_for("wrong") is None


def test_a_revoked_token_stops_working_at_once(tmp_path):
    store = TokenStore(Database(tmp_path / "monitor.db"))
    token = store.create("school")
    assert store.revoke("school")
    assert store.site_for(token) is None
    assert not store.revoke("school")
