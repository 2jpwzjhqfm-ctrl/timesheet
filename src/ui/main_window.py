"""Модуль «Интерфейс»: главное окно приложения."""

import tkinter as tk
from tkinter import messagebox
from src.ui.employees_window import EmployeesWindow
from src.auth import login
from src.ui.departments_window import DepartmentsWindow
from src.ui.check_in_out_window import CheckInOutWindow
from src.ui.timesheet_window import TimesheetWindow
from src.storage import models
from src.ui.absences_window import AbsencesWindow

BG_COLOR = "#2b2b2b"
FG_COLOR = "#f2f2f2"


class MainWindow:
    """Главное окно: меню действий в зависимости от роли."""

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Электронный табель")
        self.root.geometry("520x360")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        user = login.current_user
        self.role = user["role"]
        self.username = user["username"]

        tk.Label(
            self.root,
            text=f"Вы вошли как: {self.username} ({self.role})",
            font=("Helvetica", 12), fg=FG_COLOR, bg=BG_COLOR,
        ).pack(pady=(16, 8))

        if self.role == "admin":
            self._add_button("Сотрудники", self.on_employees)
            self._add_button("Табель (все сотрудники)", self.on_all_timesheet)
            self._add_button("Отделы", self.on_departments)
            self._add_button("Отсутствия", self.on_absences)
        else:
            self._add_button("Мой табель", self.on_my_timesheet)
            self._add_button("Отметить приход/уход", self.on_check_in_out)

        self._add_button("Выход", self.on_logout)

    def _add_button(self, text: str, command) -> None:
        tk.Button(
            self.root, text=text, width=28, command=command
        ).pack(pady=6)
        
    def on_absences(self) -> None:
        """Открывает окно учёта отсутствий."""
        AbsencesWindow(self.root)

    def on_employees(self) -> None:
        """Открывает окно управления сотрудниками."""
        EmployeesWindow(self.root)

    def on_all_timesheet(self) -> None:
        """Открывает общий табель всех сотрудников."""
        TimesheetWindow(self.root, show_all=True)

    def on_my_timesheet(self) -> None:
        """Открывает личный табель текущего пользователя."""
        TimesheetWindow(self.root, show_all=False) 

    def on_check_in_out(self) -> None:
        """Открывает окно отметки прихода и ухода."""
        CheckInOutWindow(self.root)

    def on_departments(self) -> None:
        """Открывает окно управления отделами."""
        DepartmentsWindow(self.root)

    def on_logout(self) -> None:
        login.current_user = None
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()