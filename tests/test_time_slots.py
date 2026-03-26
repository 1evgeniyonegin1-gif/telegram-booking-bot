"""Tests for time slot keyboard generation."""
import pytest
from datetime import date, datetime
from unittest.mock import patch

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Mock config before importing
import config
config.WORK_START_HOUR = 9
config.WORK_END_HOUR = 21
config.SLOT_DURATION_MIN = 60

from keyboards.time_kb import time_slots_kb


class TestTimeSlotsKb:
    """Test time slot keyboard generation."""

    @patch("keyboards.time_kb.date")
    @patch("keyboards.time_kb.datetime")
    def test_returns_keyboard(self, mock_dt, mock_date):
        mock_date.today.return_value = date(2026, 3, 20)
        mock_date.fromisoformat.return_value = date(2026, 3, 25)
        mock_dt.now.return_value = datetime(2026, 3, 20, 10, 0)
        mock_dt.combine = datetime.combine
        kb = time_slots_kb("2026-03-25", [])
        assert kb.inline_keyboard is not None

    @patch("keyboards.time_kb.date")
    @patch("keyboards.time_kb.datetime")
    def test_booked_times_excluded(self, mock_dt, mock_date):
        mock_date.today.return_value = date(2026, 3, 20)
        mock_date.fromisoformat.return_value = date(2026, 3, 25)
        mock_dt.now.return_value = datetime(2026, 3, 20, 10, 0)
        mock_dt.combine = datetime.combine
        kb = time_slots_kb("2026-03-25", ["10:00", "11:00"])
        all_texts = [btn.text for row in kb.inline_keyboard for btn in row]
        assert "10:00" not in all_texts
        assert "11:00" not in all_texts

    @patch("keyboards.time_kb.date")
    @patch("keyboards.time_kb.datetime")
    def test_has_back_button(self, mock_dt, mock_date):
        mock_date.today.return_value = date(2026, 3, 20)
        mock_date.fromisoformat.return_value = date(2026, 3, 25)
        mock_dt.now.return_value = datetime(2026, 3, 20, 10, 0)
        mock_dt.combine = datetime.combine
        kb = time_slots_kb("2026-03-25", [])
        last_row = kb.inline_keyboard[-1]
        assert last_row[0].callback_data == "back:calendar"

    @patch("keyboards.time_kb.date")
    @patch("keyboards.time_kb.datetime")
    def test_slots_grouped_by_three(self, mock_dt, mock_date):
        mock_date.today.return_value = date(2026, 3, 20)
        mock_date.fromisoformat.return_value = date(2026, 3, 25)
        mock_dt.now.return_value = datetime(2026, 3, 20, 10, 0)
        mock_dt.combine = datetime.combine
        kb = time_slots_kb("2026-03-25", [])
        # All rows except last (back button) should have <= 3 buttons
        for row in kb.inline_keyboard[:-1]:
            assert len(row) <= 3

    @patch("keyboards.time_kb.date")
    @patch("keyboards.time_kb.datetime")
    def test_all_booked_shows_only_back(self, mock_dt, mock_date):
        mock_date.today.return_value = date(2026, 3, 20)
        mock_date.fromisoformat.return_value = date(2026, 3, 25)
        mock_dt.now.return_value = datetime(2026, 3, 20, 10, 0)
        mock_dt.combine = datetime.combine
        all_hours = [f"{h:02d}:00" for h in range(9, 21)]
        kb = time_slots_kb("2026-03-25", all_hours)
        assert len(kb.inline_keyboard) == 1  # only back button
