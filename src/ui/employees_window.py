"""Модуль «Интерфейс»: окно управления сотрудниками."""

import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from src.storage import models

BG_COLOR = "#2b2b2b"
FG_COLOR = "#f2f2f2"
ENTRY_BG = "#ffffff"
ENTRY_FG = "#000000"


class EmployeesWindow:
    """Окно со списком сотрудников: добавление и удаление записей."""

    def __init__(self, master: tk.Tk) -> None:
        self.win = tk.Toplevel(master)
        self.win.title("Электронный табель — сотрудники")
        self.win.geometry("680x440")
        self.win.configure(bg=BG_COLOR)
        self.win.grab_set()  # блокируем главное окно, пока открыт раздел

        # Таблица сотрудников
        columns = ("fio", "position", "department")
        self.tree = ttk.Treeview(
            self.win, columns=columns, show="headings", height=12
        )
        self.tree.heading("fio", text="ФИО")
        self.tree.heading("position", text="Должность")
        self.tree.heading("department", text="Отдел")
        self.tree.column("fio", width=280)
        self.tree.column("position", width=170)
        self.tree.column("department", width=170)
        self.tree.pack(padx=10, pady=10, fill="both", expand=True)

        # Поля ввода нового сотрудника
        form = tk.Frame(self.win, bg=BG_COLOR)
        form.pack(padx=10, pady=(0, 8), fill="x")

        tk.Label(form, text="ФИО:", fg=FG_COLOR, bg=BG_COLOR).grid(
            row=0, column=0, padx=4, sticky="e"
        )
        self.entry_name = tk.Entry(
            form, width=24, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=ENTRY_FG
        )
        self.entry_name.grid(row=0, column=1, padx=4)

        tk.Label(form, text="Должность:", fg=FG_COLOR, bg=BG_COLOR).grid(
            row=0, column=2, padx=4, sticky="e"
        )
        self.entry_position = tk.Entry(
            form, width=20, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=ENTRY_FG
        )
        self.entry_position.grid(row=0, column=3, padx=4)

        tk.Label(form, text="Отдел:", fg=FG_COLOR, bg=BG_COLOR).grid(
            row=0, column=4, padx=4, sticky="e"
        )
        self.combo_department = ttk.Combobox(form, state="readonly", width=18)
        self._reload_departments()
        self.combo_department.grid(row=0, column=5, padx=4)

        # Кнопки действий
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

        self.refresh()

    def _reload_departments(self) -> None:
        """Заполняет выпадающий список отделов."""
        try:
            names = ["(без отдела)"] + [
                d["name"] for d in models.get_departments()
            ]
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось прочитать отделы: {exc}")
            names = ["(без отдела)"]
        self.combo_department["values"] = names
        self.combo_department.current(0)

    def refresh(self) -> None:
        """Перечитывает список сотрудников из базы и показывает в таблице."""
        self.tree.delete(*self.tree.get_children())
        try:
            employees = models.get_employees()
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось загрузить список: {exc}")
            return
        for emp in employees:
            self.tree.insert(
                "", "end", iid=str(emp["id"]),
                values=(emp["full_name"], emp["position"] or "",
                        emp["department_name"] or ""),
            )

    def on_add(self) -> None:
        """Добавляет сотрудника по данным из полей ввода."""
        full_name = self.entry_name.get().strip()
        position = self.entry_position.get().strip()
        if not full_name:
            messagebox.showwarning("Внимание", "Введите ФИО сотрудника.")
            return
        # Отдел: пустой выбор — работаем без отдела
        selected = self.combo_department.get()
        department_id = None
        if selected and selected != "(без отдела)":
            for dept in models.get_departments():
                if dept["name"] == selected:
                    department_id = dept["id"]
                    break
        try:
            models.add_employee(full_name, position, department_id)
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось добавить сотрудника: {exc}")
            return
        self.entry_name.delete(0, tk.END)
        self.entry_position.delete(0, tk.END)
        self.refresh()

    def on_delete(self) -> None:
        """Удаляет выбранного в таблице сотрудника с подтверждением."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите сотрудника в таблице.")
            return
        emp_id = int(selected[0])
        values = self.tree.item(selected[0], "values")
        if not messagebox.askyesno(
            "Подтверждение", f"Удалить сотрудника «{values[0]}»?"
        ):
            return
        try:
            models.delete_employee(emp_id)
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось удалить: {exc}")
            return
        self.refresh()
