"""Пакет тестов модуля «Табель» (просмотр записей и ФИО)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.storage import models


def test_timesheet_contains_fio():
    """В табеле вместо id сотрудника выводится ФИО."""
    emp_id = models.add_employee("Иванов Иван Иванович", "Тест-сотрудник", None)
    try:
        models.add_check_in(emp_id)
        models.add_check_out(emp_id)
        rows = models.get_timesheet(emp_id)
        assert rows, "Табель пуст, хотя отметки сделаны"
        assert all(r["full_name"] == "Иванов Иван Иванович" for r in rows)
    finally:
        conn = models.get_connection()
        conn.execute("DELETE FROM marks WHERE employee_id = ?", (emp_id,))
        conn.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
        conn.commit()
        conn.close()


def test_all_timesheet_includes_employees():
    """Общий табель объединяет записи сотрудников с их ФИО."""
    emp_id = models.add_employee("Петров Пётр Петрович", "Тест-сотрудник 2", None)
    try:
        models.add_check_in(emp_id)
        models.add_check_out(emp_id)
        rows = models.get_all_timesheet()
        assert any(
            r["employee_id"] == emp_id and r["full_name"] == "Петров Пётр Петрович"
            for r in rows
        )
    finally:
        conn = models.get_connection()
        conn.execute("DELETE FROM marks WHERE employee_id = ?", (emp_id,))
        conn.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
        conn.commit()
        conn.close()
        