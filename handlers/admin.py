"""Админ-панель: управление записями и услугами."""

from datetime import date

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

import db
from config import ADMIN_IDS
from keyboards.admin_kb import admin_menu_kb, admin_services_kb, admin_booking_actions_kb

router = Router()


# Фильтр: только админы
def is_admin(message: Message) -> bool:
    return message.from_user.id in ADMIN_IDS


class AddServiceFSM(StatesGroup):
    waiting_name = State()
    waiting_description = State()
    waiting_duration = State()
    waiting_price = State()


# --- Вход в админ-панель ---

@router.message(Command("admin"), is_admin)
async def admin_panel(message: Message) -> None:
    await message.answer("🔐 Админ-панель:", reply_markup=admin_menu_kb())


# --- Записи на сегодня ---

@router.message(F.text == "📊 Записи на сегодня", is_admin)
async def today_bookings(message: Message) -> None:
    today = date.today().isoformat()
    bookings = await db.get_bookings_for_date(today)

    if not bookings:
        await message.answer("На сегодня записей нет.")
        return

    text = f"📊 Записи на {today}:\n"
    for b in bookings:
        text += (
            f"\n⏰ {b['booking_time']} — {b['service_name']}\n"
            f"   👤 {b['user_fullname']} (ID: {b['user_id']})\n"
        )

    await message.answer(text)


# --- Все предстоящие записи ---

@router.message(F.text == "📋 Все записи", is_admin)
async def all_bookings(message: Message) -> None:
    bookings = await db.get_all_upcoming_bookings()

    if not bookings:
        await message.answer("Нет предстоящих записей.")
        return

    text = "📋 Все предстоящие записи:\n"
    for b in bookings:
        text += (
            f"\n📅 {b['booking_date']} ⏰ {b['booking_time']}\n"
            f"   📌 {b['service_name']} — {b['price']} ₽\n"
            f"   👤 {b['user_fullname']} (@{b['user_name'] or '—'})\n"
        )

    # Разбиваем на чанки если длинное
    if len(text) > 4000:
        for i in range(0, len(text), 4000):
            await message.answer(text[i:i + 4000])
    else:
        await message.answer(text)

    # Кнопки отмены для каждой записи
    for b in bookings:
        await message.answer(
            f"#{b['id']}: {b['service_name']} {b['booking_date']} {b['booking_time']}",
            reply_markup=admin_booking_actions_kb(b["id"]),
        )


@router.callback_query(F.data.startswith("adm_cancel:"))
async def admin_cancel_booking(callback: CallbackQuery) -> None:
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Нет доступа", show_alert=True)
        return

    booking_id = int(callback.data.split(":")[1])
    ok = await db.cancel_booking(booking_id)

    if ok:
        await callback.message.edit_text(f"✅ Запись #{booking_id} отменена админом.")
    else:
        await callback.message.edit_text(f"Не удалось отменить запись #{booking_id}.")
    await callback.answer()


# --- Управление услугами ---

@router.message(F.text == "⚙️ Управление услугами", is_admin)
async def manage_services(message: Message) -> None:
    services = await db.get_services(active_only=False)
    await message.answer(
        "Управление услугами:",
        reply_markup=admin_services_kb(services),
    )


@router.callback_query(F.data.startswith("adm_svc:toggle:"))
async def toggle_service(callback: CallbackQuery) -> None:
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Нет доступа", show_alert=True)
        return

    service_id = int(callback.data.split(":")[2])
    new_state = await db.toggle_service(service_id)
    status = "включена" if new_state else "выключена"
    await callback.answer(f"Услуга {status}")

    # Обновляем клавиатуру
    services = await db.get_services(active_only=False)
    await callback.message.edit_reply_markup(reply_markup=admin_services_kb(services))


@router.callback_query(F.data.startswith("adm_svc:delete:"))
async def delete_service(callback: CallbackQuery) -> None:
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Нет доступа", show_alert=True)
        return

    service_id = int(callback.data.split(":")[2])
    await db.delete_service(service_id)
    await callback.answer("Услуга удалена")

    services = await db.get_services(active_only=False)
    await callback.message.edit_reply_markup(reply_markup=admin_services_kb(services))


# --- Добавление услуги (FSM) ---

@router.callback_query(F.data == "adm_svc:add")
async def add_service_start(callback: CallbackQuery, state: FSMContext) -> None:
    if callback.from_user.id not in ADMIN_IDS:
        await callback.answer("Нет доступа", show_alert=True)
        return

    await state.set_state(AddServiceFSM.waiting_name)
    await callback.message.answer("Введите название новой услуги:")
    await callback.answer()


@router.message(AddServiceFSM.waiting_name, is_admin)
async def add_service_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text.strip())
    await state.set_state(AddServiceFSM.waiting_description)
    await message.answer("Описание услуги (или отправьте '-' чтобы пропустить):")


@router.message(AddServiceFSM.waiting_description, is_admin)
async def add_service_desc(message: Message, state: FSMContext) -> None:
    desc = "" if message.text.strip() == "-" else message.text.strip()
    await state.update_data(description=desc)
    await state.set_state(AddServiceFSM.waiting_duration)
    await message.answer("Длительность в минутах (например: 60):")


@router.message(AddServiceFSM.waiting_duration, is_admin)
async def add_service_duration(message: Message, state: FSMContext) -> None:
    try:
        duration = int(message.text.strip())
    except ValueError:
        await message.answer("Введите число. Попробуйте снова:")
        return

    await state.update_data(duration_min=duration)
    await state.set_state(AddServiceFSM.waiting_price)
    await message.answer("Цена в рублях (например: 1500):")


@router.message(AddServiceFSM.waiting_price, is_admin)
async def add_service_price(message: Message, state: FSMContext) -> None:
    try:
        price = int(message.text.strip())
    except ValueError:
        await message.answer("Введите число. Попробуйте снова:")
        return

    data = await state.get_data()
    service_id = await db.add_service(
        name=data["name"],
        description=data["description"],
        duration_min=data["duration_min"],
        price=price,
    )

    await state.clear()
    await message.answer(
        f"✅ Услуга добавлена: {data['name']} — {price} ₽",
        reply_markup=admin_menu_kb(),
    )


# --- Статистика ---

@router.message(F.text == "📈 Статистика", is_admin)
async def statistics(message: Message) -> None:
    services = await db.get_services(active_only=False)
    all_bookings = await db.get_all_upcoming_bookings()

    text = (
        "📈 Статистика:\n\n"
        f"Услуг: {len(services)} (активных: {sum(1 for s in services if s['is_active'])})\n"
        f"Предстоящих записей: {len(all_bookings)}\n"
    )

    if all_bookings:
        total_revenue = sum(b.get("price", 0) for b in all_bookings)
        text += f"Ожидаемый доход: {total_revenue} ₽\n"

    await message.answer(text)
