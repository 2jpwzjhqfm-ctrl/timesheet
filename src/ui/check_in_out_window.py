"""Модуль «Интерфейс»: окно отметки прихода и ухода."""

import sqlite3
import tkinter as tk
from tkinter import messagebox

from src.auth import login
from src.storage import models

BG_COLOR = "#2b2b2b"
FG_COLOR = "#f2f2f2"


class CheckInOutWindow:
    """Окно регистрации прихода и ухода текущего сотрудника."""

    def __init__(self, master: tk.Tk) -> None:
        self.win = tk.Toplevel(master)
        self.win.title("Электронный табель — отметка времени")
        self.win.geometry("420x260")
        self.win.configure(bg=BG_COLOR)
        self.win.grab_set()

        self.employee = models.get_employee_by_user(login.current_user)
        if self.employee is None:
            messagebox.showwarning(
                "Нет привязки",
                "К вашей учётной записи не привязан сотрудник.\n"
                "Обратитесь к администратору.",
            )
            self.win.destroy()
            return

        self.info_label = tk.Label(
            self.win, text=f"Сотрудник: {self.employee['full_name']}",
            font=("Helvetica", 12), fg=FG_COLOR, bg=BG_COLOR,
        )
        self.info_label.pack(pady=(20, 6))

        self.status_label = tk.Label(
            self.win, text="", font=("Helvetica", 13, "bold"),
            fg="#a8e6a1", bg=BG_COLOR,
        )
        self.status_label.pack(pady=8)

        buttons = tk.Frame(self.win, bg=BG_COLOR)
        buttons.pack(pady=10)
        tk.Button(buttons, text="Приход", width=14,
                  command=self.on_check_in).pack(side="left", padx=6)
        tk.Button(buttons, text="Уход", width=14,
                  command=self.on_check_out).pack(side="left", padx=6)
        tk.Button(self.win, text="Закрыть", width=12,
                  command=self.win.destroy).pack(pady=8)

        self.refresh()

    def refresh(self) -> None:
        """Обновляет строку статуса по данным базы."""
        mark = models.get_open_mark(self.employee["id"])
        if mark is None:
            self.status_label.config(
                text="Сейчас вас нет на рабочем месте", fg="#f2b8b8"
            )
        else:
            self.status_label.config(
                text=f"Вы на рабочем месте с {mark['check_in'][11:16]}",
                fg="#a8e6a1",
            )

    def on_check_in(self) -> None:
        """Регистрирует приход."""
        if models.get_open_mark(self.employee["id"]) is not None:
            messagebox.showwarning("Внимание", "Приход уже отмечен — сначала отметьте уход.")
            return
        try:
            models.add_check_in(self.employee["id"])
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось записать приход: {exc}")
            return
        messagebox.showinfo("Готово", "Приход отмечен.")
        self.refresh()

    def on_check_out(self) -> None:
        """Регистрирует уход."""
        if models.get_open_mark(self.employee["id"]) is None:
            messagebox.showwarning("Внимание", "Сначала отметьте приход.")
            return
        try:
            models.add_check_out(self.employee["id"])
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось записать уход: {exc}")
            return
        messagebox.showinfo("Готово", "Уход отмечен.")
        self.refresh()
