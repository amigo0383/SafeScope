from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from cryptography.fernet import Fernet, InvalidToken

from .config import CONFIG_FILE, KEY_FILE, SECURE_DIR


class SecureStoreError(Exception):
    pass


def _ensure_key() -> bytes:
    SECURE_DIR.mkdir(exist_ok=True)
    if KEY_FILE.exists():
        return KEY_FILE.read_bytes()
    key = Fernet.generate_key()
    KEY_FILE.write_bytes(key)
    try:
        # Best-effort restrictive permissions where supported.
        KEY_FILE.chmod(0o600)
    except OSError:
        pass
    return key


def save_config(data: dict[str, Any]) -> None:
    key = _ensure_key()
    f = Fernet(key)
    payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
    CONFIG_FILE.write_bytes(f.encrypt(payload))


def load_config() -> dict[str, Any]:
    if not CONFIG_FILE.exists():
        return {}
    key = _ensure_key()
    f = Fernet(key)
    try:
        raw = f.decrypt(CONFIG_FILE.read_bytes())
    except InvalidToken as e:
        raise SecureStoreError("Stored configuration could not be decrypted.") from e
    try:
        data = json.loads(raw.decode("utf-8"))
    except Exception as e:
        raise SecureStoreError("Stored configuration is invalid.") from e
    return data if isinstance(data, dict) else {}
