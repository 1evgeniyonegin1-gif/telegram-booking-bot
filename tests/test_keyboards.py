"""Tests for keyboard builders."""
import pytest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from keyboards.main import main_menu_kb, services_kb, confirm_kb, cancel_booking_kb


class TestMainMenuKb:
    """Test main menu keyboard."""

    def test_returns_reply_keyboard(self):
        kb = main_menu_kb()
        assert kb.keyboard is not None

    def test_has_two_rows(self):
        kb = main_menu_kb()
        assert len(kb.keyboard) == 2

    def test_first_button_is_booking(self):
        kb = main_menu_kb()
        assert "Записаться" in kb.keyboard[0][0].text

    def test_second_button_is_my_bookings(self):
        kb = main_menu_kb()
        assert "Мои записи" in kb.keyboard[1][0].text

    def test_resize_keyboard(self):
        kb = main_menu_kb()
        assert kb.resize_keyboard is True


class TestServicesKb:
    """Test services keyboard."""

    def test_empty_services(self):
        kb = services_kb([])
        assert len(kb.inline_keyboard) == 0

    def test_single_service(self):
        services = [{"id": 1, "name": "Стрижка", "price": 1500}]
        kb = services_kb(services)
        assert len(kb.inline_keyboard) == 1
        assert "Стрижка" in kb.inline_keyboard[0][0].text
        assert "1500" in kb.inline_keyboard[0][0].text

    def test_callback_data_format(self):
        services = [{"id": 42, "name": "Test", "price": 100}]
        kb = services_kb(services)
        assert kb.inline_keyboard[0][0].callback_data == "service:42"

    def test_multiple_services(self):
        services = [
            {"id": 1, "name": "A", "price": 100},
            {"id": 2, "name": "B", "price": 200},
            {"id": 3, "name": "C", "price": 300},
        ]
        kb = services_kb(services)
        assert len(kb.inline_keyboard) == 3


class TestConfirmKb:
    """Test confirm keyboard."""

    def test_has_two_buttons(self):
        kb = confirm_kb()
        assert len(kb.inline_keyboard[0]) == 2

    def test_confirm_button(self):
        kb = confirm_kb()
        assert kb.inline_keyboard[0][0].callback_data == "confirm:yes"

    def test_cancel_button(self):
        kb = confirm_kb()
        assert kb.inline_keyboard[0][1].callback_data == "confirm:no"


class TestCancelBookingKb:
    """Test cancel booking keyboard."""

    def test_callback_contains_booking_id(self):
        kb = cancel_booking_kb(123)
        assert kb.inline_keyboard[0][0].callback_data == "cancel_booking:123"
