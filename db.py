"""База данных: услуги, записи, слоты. SQLite + aiosqlite."""

import aiosqlite
from datetime import datetime, date, time
from pathlib import Path

from config import DB_PATH

_db_path = DB_PATH


async def init_db() -> None:
    """Создать таблицы если не существуют + добавить демо-услуги."""
    Path(_db_path).parent.mkdir(parents=True, exist_ok=True)

    async with aiosqlite.connect(_db_path) as db:
        await db.executescript("""
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT DEFAULT '',
                duration_min INTEGER NOT NULL DEFAULT 60,
                price INTEGER NOT NULL DEFAULT 0,
                is_active INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                user_name TEXT DEFAULT '',
                user_fullname TEXT DEFAULT '',
                service_id INTEGER NOT NULL,
                booking_date TEXT NOT NULL,
                booking_time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'confirmed',
                reminder_sent INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (service_id) REFERENCES services(id)
            );

            CREATE TABLE IF NOT EXISTS blocked_slots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slot_date TEXT NOT NULL,
                slot_time TEXT NOT NULL,
                reason TEXT DEFAULT ''
            );
        """)

        # Добавляем демо-услуги если таблица пуста
        cursor = await db.execute("SELECT COUNT(*) FROM services")
        row = await cursor.fetchone()
        if row[0] == 0:
            await db.executemany(
                "INSERT INTO services (name, description, duration_min, price) VALUES (?, ?, ?, ?)",
                [
                    ("Стрижка", "Мужская/женская стрижка", 60, 1500),
                    ("Маникюр", "Классический маникюр", 90, 2000),
                    ("Массаж", "Общий массаж 60 мин", 60, 3000),
                    ("Консультация", "Первичная консультация", 30, 500),
                ],
            )
            await db.commit()


# === Услуги ===

async def get_services(active_only: bool = True) -> list[dict]:
    async with aiosqlite.connect(_db_path) as db:
        db.row_factory = aiosqlite.Row
        query = "SELECT * FROM services"
        if active_only:
            query += " WHERE is_active = 1"
        query += " ORDER BY id"
        cursor = await db.execute(query)
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]


async def get_service(service_id: int) -> dict | None:
    async with aiosqlite.connect(_db_path) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM services WHERE id = ?", (service_id,))
        row = await cursor.fetchone()
        return dict(row) if row else None


async def add_service(name: str, description: str, duration_min: int, price: int) -> int:
    async with aiosqlite.connect(_db_path) as db:
        cursor = await db.execute(
            "INSERT INTO services (name, description, duration_min, price) VALUES (?, ?, ?, ?)",
            (name, description, duration_min, price),
        )
        await db.commit()
        return cursor.lastrowid


async def toggle_service(service_id: int) -> bool:
    """Вкл/выкл услугу. Возвращает новое состояние."""
    async with aiosqlite.connect(_db_path) as db:
        cursor = await db.execute("SELECT is_active FROM services WHERE id = ?", (service_id,))
        row = await cursor.fetchone()
        if not row:
            return False
        new_state = 0 if row[0] else 1
        await db.execute("UPDATE services SET is_active = ? WHERE id = ?", (new_state, service_id))
        await db.commit()
        return bool(new_state)


async def delete_service(service_id: int) -> None:
    async with aiosqlite.connect(_db_path) as db:
        await db.execute("DELETE FROM services WHERE id = ?", (service_id,))
        await db.commit()


# === Записи ===

async def create_booking(
    user_id: int, user_name: str, user_fullname: str,
    service_id: int, booking_date: str, booking_time: str,
) -> int:
    async with aiosqlite.connect(_db_path) as db:
        cursor = await db.execute(
            """INSERT INTO bookings
               (user_id, user_name, user_fullname, service_id, booking_date, booking_time)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, user_name, user_fullname, service_id, booking_date, booking_time),
        )
        await db.commit()
        return cursor.lastrowid


async def get_user_bookings(user_id: int) -> list[dict]:
    async with aiosqlite.connect(_db_path) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """SELECT b.*, s.name as service_name, s.price
               FROM bookings b JOIN services s ON b.service_id = s.id
               WHERE b.user_id = ? AND b.status = 'confirmed'
                 AND (b.booking_date > date('now', 'localtime')
                      OR (b.booking_date = date('now', 'localtime')
                          AND b.booking_time >= time('now', 'localtime')))
               ORDER BY b.booking_date, b.booking_time""",
            (user_id,),
        )
        return [dict(r) for r in await cursor.fetchall()]


async def cancel_booking(booking_id: int, user_id: int | None = None) -> bool:
    async with aiosqlite.connect(_db_path) as db:
        query = "UPDATE bookings SET status = 'cancelled' WHERE id = ?"
        params: list = [booking_id]
        if user_id is not None:
            query += " AND user_id = ?"
            params.append(user_id)
        cursor = await db.execute(query, params)
        await db.commit()
        return cursor.rowcount > 0


async def get_bookings_for_date(booking_date: str) -> list[dict]:
    async with aiosqlite.connect(_db_path) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """SELECT b.*, s.name as service_name, s.duration_min
               FROM bookings b JOIN services s ON b.service_id = s.id
               WHERE b.booking_date = ? AND b.status = 'confirmed'
               ORDER BY b.booking_time""",
            (booking_date,),
        )
        return [dict(r) for r in await cursor.fetchall()]


async def get_booked_times(booking_date: str) -> list[str]:
    """Все занятые слоты на дату."""
    async with aiosqlite.connect(_db_path) as db:
        cursor = await db.execute(
            "SELECT booking_time FROM bookings WHERE booking_date = ? AND status = 'confirmed'",
            (booking_date,),
        )
        rows = await cursor.fetchall()
        booked = [r[0] for r in rows]

        # Плюс заблокированные слоты
        cursor = await db.execute(
            "SELECT slot_time FROM blocked_slots WHERE slot_date = ?",
            (booking_date,),
        )
        rows = await cursor.fetchall()
        booked.extend(r[0] for r in rows)

        return booked


async def get_all_upcoming_bookings() -> list[dict]:
    """Все предстоящие записи (для админа)."""
    async with aiosqlite.connect(_db_path) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """SELECT b.*, s.name as service_name, s.price
               FROM bookings b JOIN services s ON b.service_id = s.id
               WHERE b.status = 'confirmed'
                 AND (b.booking_date > date('now', 'localtime')
                      OR (b.booking_date = date('now', 'localtime')
                          AND b.booking_time >= time('now', 'localtime')))
               ORDER BY b.booking_date, b.booking_time""",
        )
        return [dict(r) for r in await cursor.fetchall()]


# === Напоминания ===

async def get_pending_reminders(before_minutes: int) -> list[dict]:
    """Записи, которым нужно отправить напоминание."""
    async with aiosqlite.connect(_db_path) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """SELECT b.*, s.name as service_name
               FROM bookings b JOIN services s ON b.service_id = s.id
               WHERE b.status = 'confirmed'
                 AND b.reminder_sent = 0
                 AND datetime(b.booking_date || ' ' || b.booking_time)
                     BETWEEN datetime('now', 'localtime')
                     AND datetime('now', 'localtime', '+' || ? || ' minutes')""",
            (before_minutes,),
        )
        return [dict(r) for r in await cursor.fetchall()]


async def mark_reminder_sent(booking_id: int) -> None:
    async with aiosqlite.connect(_db_path) as db:
        await db.execute(
            "UPDATE bookings SET reminder_sent = 1 WHERE id = ?", (booking_id,)
        )
        await db.commit()


# === Блокировка слотов ===

async def block_slot(slot_date: str, slot_time: str, reason: str = "") -> None:
    async with aiosqlite.connect(_db_path) as db:
        await db.execute(
            "INSERT INTO blocked_slots (slot_date, slot_time, reason) VALUES (?, ?, ?)",
            (slot_date, slot_time, reason),
        )
        await db.commit()


async def unblock_slot(slot_id: int) -> None:
    async with aiosqlite.connect(_db_path) as db:
        await db.execute("DELETE FROM blocked_slots WHERE id = ?", (slot_id,))
        await db.commit()
