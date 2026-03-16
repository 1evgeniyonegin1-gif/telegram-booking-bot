"""Регистрация всех роутеров."""

from aiogram import Router

from handlers.start import router as start_router
from handlers.booking import router as booking_router
from handlers.admin import router as admin_router


def setup_routers() -> Router:
    """Собрать все роутеры в один."""
    root = Router()
    root.include_router(admin_router)   # admin первым — чтобы фильтр сработал
    root.include_router(booking_router)
    root.include_router(start_router)
    return root
