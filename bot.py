"""Точка входа: запуск бота."""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
import db
from handlers import setup_routers
from scheduler import start_reminder_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot) -> None:
    """Инициализация при старте."""
    await db.init_db()
    logger.info("Database initialized")

    # Запускаем планировщик напоминаний
    asyncio.create_task(start_reminder_scheduler(bot))
    logger.info("Reminder scheduler started")


async def main() -> None:
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN not set! Create .env file (see .env.example)")
        sys.exit(1)

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Регистрируем роутеры
    dp.include_router(setup_routers())

    # Startup callback
    dp.startup.register(on_startup)

    logger.info("Bot starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
