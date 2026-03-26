"""Tests for calendar keyboard generation."""
import pytest
from datetime import date
from unittest.mock import patch

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from keyboards.calendar_kb import calendar_kb, shift_month, MONTHS_RU, DAYS_RU


class TestShiftMonth:
    """Test month shifting logic."""

    def test_next_month_same_year(self):
        assert shift_month(2026, 3, 1) == (2026, 4)

    def test_prev_month_same_year(self):
        assert shift_month(2026, 3, -1) == (2026, 2)

    def test_next_month_year_rollover(self):
        assert shift_month(2026, 12, 1) == (2027, 1)

    def test_prev_month_year_rollover(self):
        assert shift_month(2026, 1, -1) == (2025, 12)

    def test_mid_year(self):
        assert shift_month(2026, 6, 1) == (2026, 7)
        assert shift_month(2026, 6, -1) == (2026, 5)


class TestCalendarKb:
    """Test calendar keyboard generation."""

    @patch("keyboards.calendar_kb.date")
    def test_returns_inline_keyboard(self, mock_date):
        mock_date.today.return_value = date(2026, 3, 15)
        mock_date.side_effect = lambda *a, **kw: date(*a, **kw)
        kb = calendar_kb(2026, 3)
        assert kb.inline_keyboard is not None
        assert len(kb.inline_keyboard) >= 3  # header + days_of_week + at least 1 week

    @patch("keyboards.calendar_kb.date")
    def test_header_contains_month_name(self, mock_date):
        mock_date.today.return_value = date(2026, 3, 15)
        mock_date.side_effect = lambda *a, **kw: date(*a, **kw)
        kb = calendar_kb(2026, 3)
        header = kb.inline_keyboard[0]
        assert "Март" in header[1].text
        assert "2026" in header[1].text

    @patch("keyboards.calendar_kb.date")
    def test_nav_buttons_in_header(self, mock_date):
        mock_date.today.return_value = date(2026, 3, 15)
        mock_date.side_effect = lambda *a, **kw: date(*a, **kw)
        kb = calendar_kb(2026, 3)
        header = kb.inline_keyboard[0]
        assert header[0].callback_data.startswith("cal:prev:")
        assert header[2].callback_data.startswith("cal:next:")

    @patch("keyboards.calendar_kb.date")
    def test_days_of_week_row(self, mock_date):
        mock_date.today.return_value = date(2026, 3, 15)
        mock_date.side_effect = lambda *a, **kw: date(*a, **kw)
        kb = calendar_kb(2026, 3)
        dow_row = kb.inline_keyboard[1]
        assert len(dow_row) == 7
        assert dow_row[0].text == "Пн"
        assert dow_row[6].text == "Вс"

    @patch("keyboards.calendar_kb.date")
    def test_past_days_inactive(self, mock_date):
        mock_date.today.return_value = date(2026, 3, 15)
        mock_date.side_effect = lambda *a, **kw: date(*a, **kw)
        kb = calendar_kb(2026, 3)
        # Check that day 1 (March 1) is inactive (shown as "·")
        all_buttons = [btn for row in kb.inline_keyboard[2:] for btn in row]
        past_day_btns = [b for b in all_buttons if b.callback_data == "cal:ignore" and b.text == "·"]
        assert len(past_day_btns) > 0  # some past days exist

    @patch("keyboards.calendar_kb.date")
    def test_future_days_clickable(self, mock_date):
        mock_date.today.return_value = date(2026, 3, 15)
        mock_date.side_effect = lambda *a, **kw: date(*a, **kw)
        kb = calendar_kb(2026, 3)
        all_buttons = [btn for row in kb.inline_keyboard[2:] for btn in row]
        clickable = [b for b in all_buttons if b.callback_data.startswith("cal:day:")]
        assert len(clickable) > 0
        # Day 20 should be clickable
        assert any("2026-03-20" in b.callback_data for b in clickable)


class TestConstants:
    """Test locale constants."""

    def test_months_ru_length(self):
        assert len(MONTHS_RU) == 13  # index 0 is empty

    def test_months_ru_first_empty(self):
        assert MONTHS_RU[0] == ""

    def test_days_ru_length(self):
        assert len(DAYS_RU) == 7

    def test_january(self):
        assert MONTHS_RU[1] == "Январь"

    def test_december(self):
        assert MONTHS_RU[12] == "Декабрь"
