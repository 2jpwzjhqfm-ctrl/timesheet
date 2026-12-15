"""Модуль «Хранение данных»: описание сущностей и работа с ними."""

from datetime import datetime
from typing import Optional
from src.storage.db import get_connection


# ---------- Отделы ----------

def add_department(name: str) -> int:
    """Добавляет отдел, возвращает его id."""
    conn = get_connection()
    cur = conn.execute("INSERT INTO departments (name) VALUES (?)", (name,))
    conn.commit()
    dept_id = cur.lastrowid
    conn.close()
    return dept_id


def get_departments() -> list:
    """Возвращает список всех отделов."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM departments ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_department(dept_id: int) -> None:
    """Удаляет отдел по id."""
    conn = get_connection()
    conn.execute("DELETE FROM departments WHERE id = ?", (dept_id,))
    conn.commit()
    conn.close()


# ---------- Сотрудники ----------


def add_employee(full_name: str, position: str, department_id: Optional[int]) -> int:
    """Добавляет сотрудника, возвращает его id."""
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO employees (full_name, position, department_id) VALUES (?, ?, ?)",
        (full_name, position, department_id),
    )
    conn.commit()
    emp_id = cur.lastrowid
    conn.close()
    return emp_id


def get_employees(department_id: Optional[int] = None) -> list:
    """Возвращает список сотрудников (можно фильтровать по отделу)."""
    conn = get_connection()
    if department_id is None:
        rows = conn.execute(
            """
            SELECT e.*, d.name AS department_name
            FROM employees e
            LEFT JOIN departments d ON d.id = e.department_id
            ORDER BY e.full_name
            """
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT e.*, d.name AS department_name
            FROM employees e
            LEFT JOIN departments d ON d.id = e.department_id
            WHERE e.department_id = ?
            ORDER BY e.full_name
            """,
            (department_id,),
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_employee(emp_id: int) -> None:
    """Удаляет сотрудника по id."""
    conn = get_connection()
    conn.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
    conn.commit()
    conn.close()


# ---------- Пользователи ----------


def add_user(username: str, password: str, role: str, employee_id: Optional[int]) -> int:
    """Создаёт учётную запись."""
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO users (username, password, role, employee_id) VALUES (?, ?, ?, ?)",
        (username, password, role, employee_id),
    )
    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    return user_id


def find_user(username: str):
    """Ищет пользователя по логину. Возвращает dict или None."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------- Отметки ----------


def add_check_in(employee_id: int) -> int:
    """Фиксирует приход. Если незакрытая отметка уже есть,
    новую не создаёт, а возвращает id существующей."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    row = conn.execute(
        """
        SELECT id FROM marks
        WHERE employee_id = ? AND check_out IS NULL
        ORDER BY id DESC LIMIT 1
        """,
        (employee_id,),
    ).fetchone()
    if row:
        conn.close()
        return row["id"]
    cur = conn.execute(
        "INSERT INTO marks (employee_id, check_in, date) VALUES (?, ?, ?)",
        (employee_id, now, now[:10]),
    )
    conn.commit()
    mark_id = cur.lastrowid
    conn.close()
    return mark_id


def add_check_out(employee_id: int) -> None:
    """Фиксирует уход: записывает время в последнюю незакрытую отметку."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()
    row = conn.execute(
        """
        SELECT id FROM marks
        WHERE employee_id = ? AND check_out IS NULL
        ORDER BY id DESC LIMIT 1
        """,
        (employee_id,),
    ).fetchone()
    if row:
        conn.execute(
            "UPDATE marks SET check_out = ? WHERE id = ?", (now, row["id"])
        )
        conn.commit()
    conn.close()


# ---------- Отсутствия ----------


def add_absence(employee_id: int, date_from: str, date_to: str, reason: str) -> int:
    """Регистрирует отпуск или больничный."""
    conn = get_connection()
    cur = conn.execute(
        """
        INSERT INTO absences (employee_id, date_from, date_to, reason)
        VALUES (?, ?, ?, ?)
        """,
        (employee_id, date_from, date_to, reason),
    )
    conn.commit()
    absence_id = cur.lastrowid
    conn.close()
    return absence_id


def get_employee_by_user(user: Optional[dict]):
    """Возвращает сотрудника, привязанного к учётной записи, или None."""
    if user is None or user.get("employee_id") is None:
        return None
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM employees WHERE id = ?", (user["employee_id"],)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_open_mark(employee_id: int):
    """Возвращает последнюю незакрытую отметку сотрудника или None."""
    conn = get_connection()
    row = conn.execute(
        """
        SELECT * FROM marks
        WHERE employee_id = ? AND check_out IS NULL
        ORDER BY id DESC LIMIT 1
        """,
        (employee_id,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_timesheet(employee_id: int) -> list:
    """Возвращает записи табеля одного сотрудника."""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT m.*, e.full_name
        FROM marks m
        JOIN employees e ON e.id = m.employee_id
        WHERE m.employee_id = ?
        ORDER BY m.date DESC, m.id DESC
        """,
        (employee_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_timesheet() -> list:
    """Возвращает записи табеля всех сотрудников."""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT m.*, e.full_name
        FROM marks m
        JOIN employees e ON e.id = m.employee_id
        ORDER BY m.date DESC, m.id DESC
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def calc_hours(check_in: Optional[str], check_out: Optional[str]) -> Optional[float]:
    """Считает отработанные часы между приходом и уходом."""
    if not check_in or not check_out:
        return None
    fmt = "%Y-%m-%d %H:%M:%S"
    delta = datetime.strptime(check_out, fmt) - datetime.strptime(check_in, fmt)
    return round(delta.total_seconds() / 3600, 2)


def get_absences() -> list:
    """Возвращает все отсутствия с ФИО сотрудника."""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT a.*, e.full_name
        FROM absences a
        JOIN employees e ON e.id = a.employee_id
        ORDER BY a.date_from DESC
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_absence(absence_id: int) -> None:
    """Удаляет запись об отсутствии по id."""
    conn = get_connection()
    conn.execute("DELETE FROM absences WHERE id = ?", (absence_id,))
    conn.commit()
    conn.close()
