"""Инлайн-календарь для выбора даты."""

import calendar as cal
from datetime import date, timedelta

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

DAYS_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
MONTHS_RU = [
    "", "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
    "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь",
]


def calendar_kb(year: int | None = None, month: int | None = None) -> InlineKeyboardMarkup:
    """Генерирует инлайн-календарь на месяц. Прошедшие дни неактивны."""
    today = date.today()
    year = year or today.year
    month = month or today.month

    rows: list[list[InlineKeyboardButton]] = []

    # Заголовок: < Март 2026 >
    rows.append([
        InlineKeyboardButton(text="◀️", callback_data=f"cal:prev:{year}:{month}"),
        InlineKeyboardButton(text=f"{MONTHS_RU[month]} {year}", callback_data="cal:ignore"),
        InlineKeyboardButton(text="▶️", callback_data=f"cal:next:{year}:{month}"),
    ])

    # Дни недели
    rows.append([
        InlineKeyboardButton(text=d, callback_data="cal:ignore") for d in DAYS_RU
    ])

    # Дни месяца
    month_cal = cal.monthcalendar(year, month)
    for week in month_cal:
        row = []
        for day_num in week:
            if day_num == 0:
                row.append(InlineKeyboardButton(text=" ", callback_data="cal:ignore"))
            else:
                d = date(year, month, day_num)
                if d < today:
                    row.append(InlineKeyboardButton(text="·", callback_data="cal:ignore"))
                else:
                    row.append(InlineKeyboardButton(
                        text=str(day_num),
                        callback_data=f"cal:day:{d.isoformat()}",
                    ))
        rows.append(row)

    return InlineKeyboardMarkup(inline_keyboard=rows)


def shift_month(year: int, month: int, direction: int) -> tuple[int, int]:
    """Сдвинуть месяц вперёд/назад. direction: +1 или -1."""
    month += direction
    if month > 12:
        month = 1
        year += 1
    elif month < 1:
        month = 12
        year -= 1
    return year, month
