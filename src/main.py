"""Точка входа приложения «Электронный табель»."""

from src.storage.db import init_db
from src.ui.login_window import LoginWindow


def main() -> None:
    init_db()
    LoginWindow().run()


if __name__ == "__main__":
    main()