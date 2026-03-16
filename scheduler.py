"""Планировщик напоминаний. Проверяет каждую минуту и отправляет за час до записи."""

import asyncio
import logging

from aiogram import Bot

import db
from config import REMINDER_BEFORE_MIN, TEXTS

logger = logging.getLogger(__name__)


async def start_reminder_scheduler(bot: Bot) -> None:
    """Запускает фоновый цикл проверки напоминаний."""
    logger.info("[scheduler] Reminder scheduler started")
    while True:
        try:
            await _check_and_send_reminders(bot)
        except Exception as e:
            logger.error(f"[scheduler] Error: {e}")
        await asyncio.sleep(60)  # проверяем каждую минуту


async def _check_and_send_reminders(bot: Bot) -> None:
    """Найти записи, которым пора отправить напоминание."""
    reminders = await db.get_pending_reminders(REMINDER_BEFORE_MIN)

    for booking in reminders:
        try:
            text = TEXTS["reminder"].format(
                minutes=REMINDER_BEFORE_MIN,
                service=booking["service_name"],
                time=booking["booking_time"],
            )
            await bot.send_message(booking["user_id"], text)
            await db.mark_reminder_sent(booking["id"])
            logger.info(
                f"[scheduler] Reminder sent: user={booking['user_id']}, "
                f"booking={booking['id']}"
            )
        except Exception as e:
            logger.warning(f"[scheduler] Failed to send reminder: {e}")
