"""Конфигурация бота. Все настройки через .env файл."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# === Telegram ===
BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
ADMIN_IDS: list[int] = [
    int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()
]

# === База данных ===
DB_PATH: str = os.getenv("DB_PATH", str(Path(__file__).parent / "data" / "bot.db"))

# === Рабочие часы ===
WORK_START_HOUR: int = int(os.getenv("WORK_START_HOUR", "9"))
WORK_END_HOUR: int = int(os.getenv("WORK_END_HOUR", "21"))
SLOT_DURATION_MIN: int = int(os.getenv("SLOT_DURATION_MIN", "60"))

# === Напоминания ===
REMINDER_BEFORE_MIN: int = int(os.getenv("REMINDER_BEFORE_MIN", "60"))

# === Тексты (легко кастомизировать) ===
TEXTS = {
    "welcome": (
        "Добро пожаловать! 👋\n\n"
        "Я помогу вам записаться на услугу.\n"
        "Выберите действие из меню ниже."
    ),
    "choose_service": "Выберите услугу:",
    "choose_date": "Выберите дату:",
    "choose_time": "Выберите удобное время:",
    "confirm_booking": (
        "📋 Подтвердите запись:\n\n"
        "Услуга: {service}\n"
        "Дата: {date}\n"
        "Время: {time}\n"
        "Стоимость: {price} ₽\n\n"
        "Всё верно?"
    ),
    "booking_success": (
        "✅ Вы записаны!\n\n"
        "Услуга: {service}\n"
        "Дата: {date}\n"
        "Время: {time}\n\n"
        "Мы напомним вам за {reminder} мин. до визита."
    ),
    "booking_cancelled": "❌ Запись отменена.",
    "no_slots": "К сожалению, на эту дату нет свободных слотов. Выберите другую дату.",
    "reminder": (
        "⏰ Напоминание!\n\n"
        "Через {minutes} мин. у вас запись:\n"
        "Услуга: {service}\n"
        "Время: {time}"
    ),
    "my_bookings_empty": "У вас пока нет записей.",
    "my_bookings_header": "📖 Ваши записи:\n",
}
