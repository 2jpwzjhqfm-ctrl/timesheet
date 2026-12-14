"""Модуль «Интерфейс»: окно учёта отсутствий (отпуск, больничный)."""

import datetime
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from src.storage import models

BG_COLOR = "#2b2b2b"
FG_COLOR = "#f2f2f2"
ENTRY_BG = "#ffffff"
ENTRY_FG = "#000000"

REASONS = {"Отпуск": "vacation", "Больничный": "sick"}
REASON_LABELS = {"vacation": "Отпуск", "sick": "Больничный"}


class AbsencesWindow:
    """Окно регистрации отпусков и больничных сотрудников."""

    def __init__(self, master: tk.Tk) -> None:
        self.win = tk.Toplevel(master)
        self.win.title("Электронный табель — отсутствия")
        self.win.geometry("720x460")
        self.win.configure(bg=BG_COLOR)
        self.win.grab_set()

        columns = ("fio", "date_from", "date_to", "reason")
        self.tree = ttk.Treeview(
            self.win, columns=columns, show="headings", height=10
        )
        self.tree.heading("fio", text="Сотрудник")
        self.tree.heading("date_from", text="С")
        self.tree.heading("date_to", text="По")
        self.tree.heading("reason", text="Причина")
        self.tree.column("fio", width=260)
        self.tree.column("date_from", width=110, anchor="center")
        self.tree.column("date_to", width=110, anchor="center")
        self.tree.column("reason", width=140, anchor="center")
        self.tree.pack(padx=10, pady=10, fill="both", expand=True)

        # Форма добавления
        form = tk.Frame(self.win, bg=BG_COLOR)
        form.pack(pady=(0, 8))

        tk.Label(form, text="Сотрудник:", fg=FG_COLOR, bg=BG_COLOR).grid(
            row=0, column=0, padx=4, sticky="e"
        )
        self.combo_employee = ttk.Combobox(form, state="readonly", width=22)
        self.combo_employee.grid(row=0, column=1, padx=4)

        tk.Label(form, text="С:", fg=FG_COLOR, bg=BG_COLOR).grid(
            row=0, column=2, padx=4, sticky="e"
        )
        self.entry_from = tk.Entry(form, width=11, bg=ENTRY_BG, fg=ENTRY_FG)
        self.entry_from.grid(row=0, column=3, padx=4)

        tk.Label(form, text="По:", fg=FG_COLOR, bg=BG_COLOR).grid(
            row=0, column=4, padx=4, sticky="e"
        )
        self.entry_to = tk.Entry(form, width=11, bg=ENTRY_BG, fg=ENTRY_FG)
        self.entry_to.grid(row=0, column=5, padx=4)

        tk.Label(form, text="Причина:", fg=FG_COLOR, bg=BG_COLOR).grid(
            row=0, column=6, padx=4, sticky="e"
        )
        self.combo_reason = ttk.Combobox(
            form, state="readonly", width=12, values=list(REASONS)
        )
        self.combo_reason.current(0)
        self.combo_reason.grid(row=0, column=7, padx=4)

        buttons = tk.Frame(self.win, bg=BG_COLOR)
        buttons.pack(pady=(0, 10))
        tk.Button(buttons, text="Добавить", width=12, command=self.on_add).pack(
            side="left", padx=4
        )
        tk.Button(buttons, text="Удалить", width=12, command=self.on_delete).pack(
            side="left", padx=4
        )
        tk.Button(buttons, text="Закрыть", width=12,
                  command=self.win.destroy).pack(side="left", padx=4)

        self._reload_employees()
        self.refresh()

    def _reload_employees(self) -> None:
        """Заполняет список сотрудников."""
        try:
            self.employees = models.get_employees()
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось загрузить сотрудников: {exc}")
            self.employees = []
        names = [e["full_name"] for e in self.employees]
        self.combo_employee["values"] = names
        if names:
            self.combo_employee.current(0)

    def refresh(self) -> None:
        """Перечитывает список отсутствий из базы."""
        self.tree.delete(*self.tree.get_children())
        try:
            absences = models.get_absences()
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось загрузить список: {exc}")
            return
        for absence in absences:
            self.tree.insert(
                "", "end", iid=str(absence["id"]),
                values=(absence["full_name"], absence["date_from"],
                        absence["date_to"], REASON_LABELS[absence["reason"]]),
            )

    def on_add(self) -> None:
        """Добавляет отсутствие с проверкой данных."""
        if not self.employees:
            messagebox.showwarning("Внимание", "Сначала добавьте сотрудников.")
            return
        index = self.combo_employee.current()
        employee = self.employees[index]
        date_from = self.entry_from.get().strip()
        date_to = self.entry_to.get().strip()
        if not date_from or not date_to:
            messagebox.showwarning(
                "Внимание", "Введите обе даты в формате ГГГГ-ММ-ДД."
            )
            return
        try:
            d_from = datetime.datetime.strptime(date_from, "%Y-%m-%d").date()
            d_to = datetime.datetime.strptime(date_to, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror(
                "Ошибка", "Неверный формат даты. Пример: 2026-12-20."
            )
            return
        if d_to < d_from:
            messagebox.showwarning("Внимание", "Дата «по» раньше даты «с».")
            return
        try:
            models.add_absence(
                employee["id"], date_from, date_to, REASONS[self.combo_reason.get()]
            )
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось добавить запись: {exc}")
            return
        self.entry_from.delete(0, tk.END)
        self.entry_to.delete(0, tk.END)
        self.refresh()

    def on_delete(self) -> None:
        """Удаляет выбранное отсутствие."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите запись в таблице.")
            return
        if not messagebox.askyesno("Подтверждение", "Удалить выбранную запись?"):
            return
        try:
            models.delete_absence(int(selected[0]))
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось удалить: {exc}")
            return
        self.refresh()
