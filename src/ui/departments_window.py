"""Модуль «Интерфейс»: окно управления отделами."""

import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from src.storage import models

BG_COLOR = "#2b2b2b"
FG_COLOR = "#f2f2f2"
ENTRY_BG = "#ffffff"
ENTRY_FG = "#000000"


class DepartmentsWindow:
    """Окно со списком отделов: добавление и удаление."""

    def __init__(self, master: tk.Tk) -> None:
        self.win = tk.Toplevel(master)
        self.win.title("Электронный табель — отделы")
        self.win.geometry("440x360")
        self.win.configure(bg=BG_COLOR)
        self.win.grab_set()

        # Список отделов
        self.tree = ttk.Treeview(
            self.win, columns=("name",), show="headings", height=10
        )
        self.tree.heading("name", text="Название отдела")
        self.tree.column("name", width=380)
        self.tree.pack(padx=10, pady=10, fill="both", expand=True)

        # Поле ввода нового отдела
        form = tk.Frame(self.win, bg=BG_COLOR)
        form.pack(pady=(0, 8))
        tk.Label(form, text="Название:", fg=FG_COLOR, bg=BG_COLOR).pack(
            side="left", padx=4
        )
        self.entry_name = tk.Entry(
            form, width=24, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=ENTRY_FG
        )
        self.entry_name.pack(side="left", padx=4)

        # Кнопки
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

    def refresh(self) -> None:
        """Перечитывает список отделов из базы."""
        self.tree.delete(*self.tree.get_children())
        try:
            departments = models.get_departments()
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось загрузить отделы: {exc}")
            return
        for dept in departments:
            self.tree.insert("", "end", iid=str(dept["id"]),
                             values=(dept["name"],))

    def on_add(self) -> None:
        """Добавляет отдел с проверкой на дубликаты."""
        name = self.entry_name.get().strip()
        if not name:
            messagebox.showwarning("Внимание", "Введите название отдела.")
            return
        if any(d["name"].lower() == name.lower() for d in models.get_departments()):
            messagebox.showwarning(
                "Внимание", f"Отдел «{name}» уже есть в списке."
            )
            return
        try:
            models.add_department(name)
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось добавить отдел: {exc}")
            return
        self.entry_name.delete(0, tk.END)
        self.refresh()

    def on_delete(self) -> None:
        """Удаляет выбранный отдел с подтверждением."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите отдел в списке.")
            return
        dept_id = int(selected[0])
        name = self.tree.item(selected[0], "values")[0]
        if not messagebox.askyesno(
            "Подтверждение",
            f"Удалить отдел «{name}»? Сотрудники этого отдела останутся, "
            f"но потеряют привязку.",
        ):
            return
        try:
            models.delete_department(dept_id)
        except sqlite3.Error as exc:
            messagebox.showerror("Ошибка", f"Не удалось удалить отдел: {exc}")
            return
        self.refresh()
