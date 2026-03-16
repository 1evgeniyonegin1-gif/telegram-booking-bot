"""Процесс записи: выбор услуги → дата → время → подтверждение."""

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

import db
from config import TEXTS, REMINDER_BEFORE_MIN
from keyboards.main import services_kb, confirm_kb
from keyboards.calendar_kb import calendar_kb, shift_month
from keyboards.time_kb import time_slots_kb

router = Router()


class BookingFSM(StatesGroup):
    choosing_service = State()
    choosing_date = State()
    choosing_time = State()
    confirming = State()


# --- Шаг 1: Выбор услуги ---

@router.message(F.text == "📝 Записаться")
async def start_booking(message: Message, state: FSMContext) -> None:
    services = await db.get_services()
    if not services:
        await message.answer("Пока нет доступных услуг.")
        return
    await state.set_state(BookingFSM.choosing_service)
    await message.answer(TEXTS["choose_service"], reply_markup=services_kb(services))


@router.callback_query(BookingFSM.choosing_service, F.data.startswith("service:"))
async def service_chosen(callback: CallbackQuery, state: FSMContext) -> None:
    service_id = int(callback.data.split(":")[1])
    service = await db.get_service(service_id)
    if not service:
        await callback.answer("Услуга не найдена", show_alert=True)
        return

    await state.update_data(service_id=service_id, service=service)
    await state.set_state(BookingFSM.choosing_date)
    await callback.message.edit_text(
        TEXTS["choose_date"],
        reply_markup=calendar_kb(),
    )
    await callback.answer()


# --- Шаг 2: Выбор даты (инлайн-календарь) ---

@router.callback_query(BookingFSM.choosing_date, F.data.startswith("cal:"))
async def calendar_action(callback: CallbackQuery, state: FSMContext) -> None:
    parts = callback.data.split(":")

    if parts[1] == "ignore":
        await callback.answer()
        return

    if parts[1] == "prev":
        year, month = int(parts[2]), int(parts[3])
        year, month = shift_month(year, month, -1)
        await callback.message.edit_reply_markup(reply_markup=calendar_kb(year, month))
        await callback.answer()
        return

    if parts[1] == "next":
        year, month = int(parts[2]), int(parts[3])
        year, month = shift_month(year, month, +1)
        await callback.message.edit_reply_markup(reply_markup=calendar_kb(year, month))
        await callback.answer()
        return

    if parts[1] == "day":
        selected_date = parts[2]  # YYYY-MM-DD
        data = await state.get_data()
        service = data.get("service", {})
        duration = service.get("duration_min", 60)

        booked = await db.get_booked_times(selected_date)
        kb = time_slots_kb(selected_date, booked, duration)

        # Проверяем есть ли свободные слоты (кроме кнопки "назад")
        free_count = sum(1 for row in kb.inline_keyboard for btn in row if btn.callback_data and btn.callback_data.startswith("time:"))
        if free_count == 0:
            await callback.answer(TEXTS["no_slots"], show_alert=True)
            return

        await state.update_data(selected_date=selected_date)
        await state.set_state(BookingFSM.choosing_time)
        await callback.message.edit_text(
            f"{TEXTS['choose_time']}\n📅 Дата: {selected_date}",
            reply_markup=kb,
        )
        await callback.answer()


# --- Шаг 3: Выбор времени ---

@router.callback_query(BookingFSM.choosing_time, F.data.startswith("time:"))
async def time_chosen(callback: CallbackQuery, state: FSMContext) -> None:
    selected_time = callback.data.split(":")[1] + ":" + callback.data.split(":")[2]
    data = await state.get_data()
    service = data["service"]

    await state.update_data(selected_time=selected_time)
    await state.set_state(BookingFSM.confirming)

    text = TEXTS["confirm_booking"].format(
        service=service["name"],
        date=data["selected_date"],
        time=selected_time,
        price=service["price"],
    )
    await callback.message.edit_text(text, reply_markup=confirm_kb())
    await callback.answer()


@router.callback_query(BookingFSM.choosing_time, F.data == "back:calendar")
async def back_to_calendar(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(BookingFSM.choosing_date)
    await callback.message.edit_text(TEXTS["choose_date"], reply_markup=calendar_kb())
    await callback.answer()


# --- Шаг 4: Подтверждение ---

@router.callback_query(BookingFSM.confirming, F.data.startswith("confirm:"))
async def confirm_booking(callback: CallbackQuery, state: FSMContext) -> None:
    action = callback.data.split(":")[1]

    if action == "no":
        await state.clear()
        await callback.message.edit_text(TEXTS["booking_cancelled"])
        await callback.answer()
        return

    # Сохраняем запись
    data = await state.get_data()
    user = callback.from_user

    booking_id = await db.create_booking(
        user_id=user.id,
        user_name=user.username or "",
        user_fullname=user.full_name or "",
        service_id=data["service_id"],
        booking_date=data["selected_date"],
        booking_time=data["selected_time"],
    )

    text = TEXTS["booking_success"].format(
        service=data["service"]["name"],
        date=data["selected_date"],
        time=data["selected_time"],
        reminder=REMINDER_BEFORE_MIN,
    )

    await state.clear()
    await callback.message.edit_text(text)
    await callback.answer("Записано!")

    # Уведомляем админов
    from config import ADMIN_IDS
    admin_text = (
        f"📩 Новая запись!\n\n"
        f"Клиент: {user.full_name} (@{user.username or 'нет'})\n"
        f"Услуга: {data['service']['name']}\n"
        f"Дата: {data['selected_date']}\n"
        f"Время: {data['selected_time']}\n"
        f"Стоимость: {data['service']['price']} ₽"
    )
    for admin_id in ADMIN_IDS:
        try:
            await callback.bot.send_message(admin_id, admin_text)
        except Exception:
            pass
