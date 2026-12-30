"""Encryption of the secrets that are stored."""
import base64
import hashlib
import os
import secrets
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken

MIN_KEY_LENGTH = 32


class UnreadableSecretError(Exception):
    """The stored secret was encrypted with another key."""


class SecretCipher:
    """Encrypts what must be readable again, such as the secret of a Proxmox token."""

    def __init__(self, key: str) -> None:
        if len(key) < MIN_KEY_LENGTH:
            raise ValueError(f"The encryption key must be at least {MIN_KEY_LENGTH} characters")
        # Fernet wants exactly 32 bytes; hashing lets any long random text serve as the key.
        digest = hashlib.sha256(key.encode()).digest()
        self._fernet = Fernet(base64.urlsafe_b64encode(digest))

    def encrypt(self, secret: str) -> str:
        return self._fernet.encrypt(secret.encode()).decode()

    def decrypt(self, encrypted: str) -> str:
        try:
            return self._fernet.decrypt(encrypted.encode()).decode()
        except InvalidToken as error:
            raise UnreadableSecretError from error


def load_or_create_key(path: Path) -> str:
    """The key stays outside the database, so a copy of the database alone gives nothing away."""
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as file:
            file.write(secrets.token_urlsafe(48))
    return path.read_text(encoding="utf-8").strip()
