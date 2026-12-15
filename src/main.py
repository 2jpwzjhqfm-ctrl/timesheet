"""Модуль «Главный модуль»: точка запуска приложения."""

import logging

from src.auth import login
from src.storage import db
from src.ui.login_window import LoginWindow
from src.ui.main_window import MainWindow


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    logging.getLogger(__name__).setLevel(logging.DEBUG)

    logging.info("Запуск приложения «Табель учёта рабочего времени»")
    db.init_db()

    login_window = LoginWindow()
    login_window.run()

    if login.current_user is not None:
        logging.info("Успешная аутентификация пользователя %s", login.current_user)
        MainWindow().run()

    logging.info("Завершение работы приложения")


if __name__ == "__main__":
    main()
