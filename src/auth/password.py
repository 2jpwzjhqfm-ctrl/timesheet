"""Модуль «Аутентификация»: хранение и проверка паролей."""

import hashlib
import os


def hash_password(password: str) -> str:
    """Возвращает хэш пароля в формате 'salt$hash'."""
    salt = os.urandom(16).hex()
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    """Проверяет пароль: сравнивает хэш с сохранённым значением."""
    try:
        salt, digest = stored.split("$", 1)
    except ValueError:
        return False
    candidate = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return candidate == digest
