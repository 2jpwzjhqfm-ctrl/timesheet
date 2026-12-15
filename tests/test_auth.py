"""Пакет тестов модуля «Аутентификация»."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.auth import login
from src.storage import models


def test_login_success():
    """Верный логин и пароль → вход выполнен."""
    assert login.login("admin", "admin123") is True
    assert login.current_user is not None
    assert login.current_user["role"] == "admin"


def test_login_wrong_password():
    """Неверный пароль → вход не выполнен."""
    assert login.login("admin", "неверный") is False


def test_login_unknown_user():
    """Несуществующий пользователь → вход не выполнен."""
    assert login.login("нет_такого", "пароль") is False


def test_logout():
    """После выхода текущий пользователь сбрасывается."""
    login.login("admin", "admin123")
    login.logout()
    assert login.current_user is None
