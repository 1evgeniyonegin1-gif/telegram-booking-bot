"""Обработчик /start и главное меню."""

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message

import db
from config import TEXTS, ADMIN_IDS
from keyboards.main import main_menu_kb, cancel_booking_kb
from keyboards.admin_kb import admin_menu_kb

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(TEXTS["welcome"], reply_markup=main_menu_kb())


@router.message(F.text == "📖 Мои записи")
async def my_bookings(message: Message) -> None:
    bookings = await db.get_user_bookings(message.from_user.id)
    if not bookings:
        await message.answer(TEXTS["my_bookings_empty"])
        return

    text = TEXTS["my_bookings_header"]
    for b in bookings:
        text += (
            f"\n📌 {b['service_name']}\n"
            f"   📅 {b['booking_date']} в {b['booking_time']}\n"
            f"   💰 {b['price']} ₽\n"
        )
        # Кнопка отмены для каждой записи
    # Показываем кнопку отмены для последней записи (или всех)
    if bookings:
        await message.answer(text)
        for b in bookings:
            await message.answer(
                f"Отменить: {b['service_name']} {b['booking_date']} {b['booking_time']}?",
                reply_markup=cancel_booking_kb(b["id"]),
            )


@router.callback_query(F.data.startswith("cancel_booking:"))
async def cancel_my_booking(callback) -> None:
    booking_id = int(callback.data.split(":")[1])
    ok = await db.cancel_booking(booking_id, user_id=callback.from_user.id)
    if ok:
        await callback.message.edit_text("✅ Запись отменена.")
    else:
        await callback.message.edit_text("Не удалось отменить запись.")
    await callback.answer()


@router.message(F.text == "🔙 Обычное меню")
async def back_to_user_menu(message: Message) -> None:
    await message.answer("Главное меню:", reply_markup=main_menu_kb())
