"""Модуль «Главный модуль»: точка запуска приложения."""

from src.auth import login
from src.ui.login_window import LoginWindow
from src.ui.main_window import MainWindow


def main() -> None:
    login_window = LoginWindow()
    login_window.run()
    if login.current_user is not None:
        MainWindow().run()


if __name__ == "__main__":
    main()