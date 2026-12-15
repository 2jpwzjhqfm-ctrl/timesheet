"""Модуль «Аутентификация»: вход в систему."""

from src.auth.password import verify_password
from src.storage import models

# Текущий пользователь приложения (заполняется после успешного входа)
current_user = None


def login(username: str, password: str) -> bool:
    """Проверяет учётные данные. При успехе запоминает пользователя."""
    global current_user
    user = models.find_user(username)
    if user is None:
        return False
    if not verify_password(password, user["password"]):
        return False
    current_user = user
    return True


def logout() -> None:
    """Выход из системы."""
    global current_user
    current_user = None


def is_admin() -> bool:
    """Проверяет, что текущий пользователь — администратор."""
    return current_user is not None and current_user["role"] == "admin"
