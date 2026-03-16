"""Клавиатура выбора времени."""

from datetime import time, date, datetime, timedelta

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import WORK_START_HOUR, WORK_END_HOUR, SLOT_DURATION_MIN


def time_slots_kb(
    selected_date: str,
    booked_times: list[str],
    duration_min: int | None = None,
) -> InlineKeyboardMarkup:
    """Генерирует кнопки со свободными слотами.

    Args:
        selected_date: дата в формате YYYY-MM-DD
        booked_times: список занятых времён ["10:00", "11:00"]
        duration_min: длительность услуги (для правильного расчёта последнего слота)
    """
    duration = duration_min or SLOT_DURATION_MIN
    today = date.today()
    sel_date = date.fromisoformat(selected_date)
    now = datetime.now()

    slots: list[str] = []
    current = datetime.combine(sel_date, time(WORK_START_HOUR, 0))
    end = datetime.combine(sel_date, time(WORK_END_HOUR, 0)) - timedelta(minutes=duration)

    while current <= end:
        slot_str = current.strftime("%H:%M")
        # Пропускаем прошедшие слоты если дата — сегодня
        if sel_date == today and current <= now:
            current += timedelta(minutes=SLOT_DURATION_MIN)
            continue
        # Пропускаем занятые
        if slot_str not in booked_times:
            slots.append(slot_str)
        current += timedelta(minutes=SLOT_DURATION_MIN)

    # Разбиваем на ряды по 3
    rows: list[list[InlineKeyboardButton]] = []
    for i in range(0, len(slots), 3):
        row = [
            InlineKeyboardButton(
                text=s, callback_data=f"time:{s}",
            )
            for s in slots[i:i + 3]
        ]
        rows.append(row)

    # Кнопка назад
    rows.append([InlineKeyboardButton(text="◀️ Назад к датам", callback_data="back:calendar")])

    return InlineKeyboardMarkup(inline_keyboard=rows)
