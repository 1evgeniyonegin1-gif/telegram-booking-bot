"""Клавиатуры админ-панели."""

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
)


def admin_menu_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Записи на сегодня"), KeyboardButton(text="📋 Все записи")],
            [KeyboardButton(text="⚙️ Управление услугами"), KeyboardButton(text="📈 Статистика")],
            [KeyboardButton(text="🔙 Обычное меню")],
        ],
        resize_keyboard=True,
    )


def admin_services_kb(services: list[dict]) -> InlineKeyboardMarkup:
    buttons = []
    for s in services:
        status = "✅" if s["is_active"] else "❌"
        buttons.append([
            InlineKeyboardButton(
                text=f"{status} {s['name']} — {s['price']} ₽",
                callback_data=f"adm_svc:toggle:{s['id']}",
            ),
            InlineKeyboardButton(
                text="🗑",
                callback_data=f"adm_svc:delete:{s['id']}",
            ),
        ])
    buttons.append([
        InlineKeyboardButton(text="➕ Добавить услугу", callback_data="adm_svc:add"),
    ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def admin_booking_actions_kb(booking_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="❌ Отменить",
                callback_data=f"adm_cancel:{booking_id}",
            ),
        ],
    ])
