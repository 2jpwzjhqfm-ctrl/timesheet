"""Модуль «Хранение данных»: подключение к БД и создание схемы."""

import configparser
import sqlite3
from pathlib import Path

# Корень проекта — папка, где лежит config.ini
BASE_DIR = Path(__file__).resolve().parents[2]

CONFIG_FILE = BASE_DIR / "config.ini"


def get_db_path() -> Path:
    """Читает путь к базе данных из config.ini."""
    config = configparser.ConfigParser()
    config.read(CONFIG_FILE, encoding="utf-8")
    return BASE_DIR / config["database"]["path"]


def get_connection() -> sqlite3.Connection:
    """Возвращает подключение к базе данных."""
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    # Строки из БД будут возвращаться как обычные словари
    conn.row_factory = sqlite3.Row
    # Включаем проверку внешних ключей
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Создаёт таблицы, если их ещё нет."""
    conn = get_connection()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS departments (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS employees (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name      TEXT NOT NULL,
            position       TEXT,
            department_id  INTEGER REFERENCES departments(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS users (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            username     TEXT NOT NULL UNIQUE,
            password     TEXT NOT NULL,   -- здесь будет хэш, не открытый пароль
            role         TEXT NOT NULL CHECK (role IN ('admin', 'user')),
            employee_id  INTEGER REFERENCES employees(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS marks (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id  INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
            check_in     TEXT,
            check_out    TEXT,
            date         TEXT NOT NULL    -- формат YYYY-MM-DD
        );

        CREATE TABLE IF NOT EXISTS absences (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id  INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
            date_from    TEXT NOT NULL,
            date_to      TEXT NOT NULL,
            reason       TEXT NOT NULL CHECK (reason IN ('vacation', 'sick'))
        );
        """
    )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("База данных создана:", get_db_path())
