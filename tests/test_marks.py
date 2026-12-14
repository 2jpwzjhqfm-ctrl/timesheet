"""Пакет тестов модуля «Отметки» (приход/уход и подсчёт часов)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.storage import models


def test_calc_hours_full_day():
    """Полный рабочий день: с 9:00 до 18:00 — 9 часов."""
    assert models.calc_hours("2026-12-14 09:00:00", "2026-12-14 18:00:00") == 9.0


def test_calc_hours_partial():
    """Неполный день: 45 минут — 0.75 часа."""
    assert models.calc_hours("2026-12-14 09:00:00", "2026-12-14 09:45:00") == 0.75


def test_calc_hours_open_mark():
    """Незакрытая отметка (нет ухода) — часы не считаются."""
    assert models.calc_hours("2026-12-14 09:00:00", None) is None
    assert models.calc_hours(None, None) is None


def test_check_in_out_cycle():
    """Полный цикл: приход, повторный приход отклонён, уход закрывает отметку."""
    emp_id = models.add_employee("Тестовый Тест Тестович", "Тестер", None)
    try:
        # Незакрытых отметок у тестового сотрудника нет
        assert models.get_open_mark(emp_id) is None

        # Приход
        models.add_check_in(emp_id)
        mark = models.get_open_mark(emp_id)
        assert mark is not None
        assert mark["check_in"] is not None
        assert mark["check_out"] is None

        # Повторный приход не создаёт вторую отметку
        first_mark_id = mark["id"]
        models.add_check_in(emp_id)
        assert models.get_open_mark(emp_id)["id"] == first_mark_id

        # Уход закрывает отметку
        models.add_check_out(emp_id)
        assert models.get_open_mark(emp_id) is None
    finally:
        # Чистим за собой: тестовые отметки и сотрудник не нужны в базе
        conn = models.get_connection()
        conn.execute("DELETE FROM marks WHERE employee_id = ?", (emp_id,))
        conn.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
        conn.commit()
        conn.close()
