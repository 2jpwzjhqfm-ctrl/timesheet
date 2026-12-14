"""Модуль «Интерфейс»: окно входа в систему."""

import tkinter as tk
from tkinter import messagebox

from src.auth import login

# Цвета оформления (не зависят от системной темы)
BG_COLOR = "#2b2b2b"      # фон окна
FG_COLOR = "#f2f2f2"      # цвет текста надписей
ENTRY_BG = "#ffffff"      # фон полей ввода
ENTRY_FG = "#000000"      # цвет текста в полях


class LoginWindow:
    """Окно входа: поля логина и пароля, кнопка «Войти»."""

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Электронный табель — вход")
        self.root.geometry("360x220")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        tk.Label(
            self.root, text="Логин:",
            font=("Helvetica", 13), fg=FG_COLOR, bg=BG_COLOR,
        ).grid(row=0, column=0, padx=10, pady=8, sticky="e")

        self.entry_login = tk.Entry(
            self.root, width=25, bg=ENTRY_BG, fg=ENTRY_FG,
            insertbackground=ENTRY_FG,
        )
        self.entry_login.grid(row=0, column=1, padx=10, pady=8)

        tk.Label(
            self.root, text="Пароль:",
            font=("Helvetica", 13), fg=FG_COLOR, bg=BG_COLOR,
        ).grid(row=1, column=0, padx=10, pady=8, sticky="e")

        self.entry_password = tk.Entry(
            self.root, width=25, show="*",
            bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=ENTRY_FG,
        )
        self.entry_password.grid(row=1, column=1, padx=10, pady=8)

        self.button_login = tk.Button(
            self.root, text="Войти", width=15, command=self.on_login
        )
        self.button_login.grid(row=2, column=0, columnspan=2, pady=16)

        # После открытия окна курсор сразу в поле логина
        self.entry_login.focus_set()

    def on_login(self) -> None:
        """Обработчик нажатия кнопки «Войти»."""
        username = self.entry_login.get().strip()
        password = self.entry_password.get()

        if not username or not password:
            messagebox.showwarning("Внимание", "Заполните оба поля.")
            return

        if login.login(username, password):
            role = login.current_user["role"]
            messagebox.showinfo(
                "Добро пожаловать",
                f"Вход выполнен.\nРоль: {role}.",
            )
            self.root.destroy()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль.")
            self.entry_password.delete(0, tk.END)

    def run(self) -> None:
        self.root.mainloop()