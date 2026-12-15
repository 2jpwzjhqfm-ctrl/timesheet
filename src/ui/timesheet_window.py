"""Модуль «Интерфейс»: окно просмотра табеля."""

import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from src.storage import models

BG_COLOR = "#2b2b2b"
FG_COLOR = "#f2f2f2"


class TimesheetWindow:
    """Окно табеля: записи о приходе/уходе и отработанные часы."""

    def __init__(self, master: tk.Tk, show_all: bool = False) -> None:
        self.win = tk.Toplevel(master)
        self.win.title(
            "Электронный табель — все сотрудники"
            if show_all else "Электронный табель — мой табель"
        )
        self.win.geometry("720x440")
        self.win.configure(bg=BG_COLOR)
        self.win.grab_set()
        self.show_all = show_all

        columns = ("date", "fio", "check_in", "check_out", "hours")
        self.tree = ttk.Treeview(
            self.win, columns=columns, show="headings", height=12
        )
        self.tree.heading("date", text="Дата")
        self.tree.heading("fio", text="ФИО")
        self.tree.heading("check_in", text="Приход")
        self.tree.heading("check_out", text="Уход")
        self.tree.heading("hours", text="Часы")
        self.tree.column("date", width=100, anchor="center")
        self.tree.column("fio", width=220)
        self.tree.column("check_in", width=90, anchor="center")
        self.tree.column("check_out", width=90, anchor="center")
        self.tree.column("hours", width=70, anchor="center")
        self.tree.pack(padx=10, pady=10, fill="both", expand=True)

        self.total_label = tk.Label(
            self.win, text="", font=("Helvetica", 11, "bold"),
            fg=FG_COLOR, bg=BG_COLOR,
        )
        self.total_label.pack(pady=(0, 6))

        tk.Button(self.win, text="Закрыть", width=12,
                  command=self.win.destroy).pack(pady=(0, 10))

        self.refresh()

    def refresh(self) -> None:
        """Загружает записи табеля из базы и показывает их в таблице."""
        self.tree.delete(*self.tree.get_children())
        try:
            if self.show_all:
                rows = models.get_all_timesheet()
            else:
                from src.auth import login
                employee = models.get_employee_by_user(login.current_user)
                if employee is None:
                    messagebox.showwarning(
                        "Нет привязки",
                        "К учётной записи не привязан сотрудник."
                    )
                    self.win.destroy()
                    return
                rows = models.get_timesheet(employee["id"])
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось загрузить табель: {exc}")
            return

        total = 0.0
        for mark in rows:
            hours = models.calc_hours(mark["check_in"], mark["check_out"])
            if hours is not None:
                total += hours
            self.tree.insert("", "end", values=(
                mark["date"],
                mark["full_name"],
                (mark["check_in"] or "")[11:16],
                (mark["check_out"] or "—")[11:16] if mark["check_out"] else "—",
                f"{hours:.2f}" if hours is not None else "—",
            ))
        self.total_label.config(text=f"Всего отработано: {total:.2f} ч")

        if not rows:
            messagebox.showinfo("Пусто", "Записей табеля пока нет.")
