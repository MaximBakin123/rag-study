import aiosqlite
from config import DB_NAME, ROOMS_TABLE, REVIEWS_TABLE

async def create_table():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(f"""
        CREATE TABLE IF NOT EXISTS {ROOMS_TABLE} (
            room_number INTEGER PRIMARY KEY,
            price INTEGER,
            is_booked INTEGER DEFAULT 0,
            guest_name TEXT,
            guest_phone TEXT,
            nights INTEGER
        )
        """)
        await db.execute(f"""
        CREATE TABLE IF NOT EXISTS {REVIEWS_TABLE} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rating INTEGER,
            review_text TEXT
        )
        """)
        # Добавляем тестовые номера, если таблица пустая
        cursor = await db.execute(f"SELECT COUNT(*) FROM {ROOMS_TABLE}")
        count = (await cursor.fetchone())[0]
        if count == 0:
            await db.executemany(
                f"INSERT INTO {ROOMS_TABLE} (room_number, price, is_booked) VALUES (?, ?, 0)",
                [(101, 3500), (102, 4200), (201, 6000)]
            )
        await db.commit()

async def view_rooms() -> str:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            f"SELECT room_number, price FROM {ROOMS_TABLE} WHERE is_booked = 0"
        )
        rows = await cursor.fetchall()
        if not rows:
            return "К сожалению, свободных номеров сейчас нет."
        return "\n".join([f"Номер {r[0]} — {r[1]} руб./ночь" for r in rows])

async def book_room(room_number: int, guest_name: str, guest_phone: str, nights: int) -> str:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            f"SELECT is_booked FROM {ROOMS_TABLE} WHERE room_number = ?",
            (room_number,)
        )
        row = await cursor.fetchone()
        if not row:
            return f"Номер {room_number} не существует."
        if row[0] == 1:
            return f"Номер {room_number} уже занят."

        await db.execute(
            f"""UPDATE {ROOMS_TABLE}
                SET is_booked = 1, guest_name = ?, guest_phone = ?, nights = ?
                WHERE room_number = ?""",
            (guest_name, guest_phone, nights, room_number)
        )
        await db.commit()
        return f"Номер {room_number} успешно забронирован на имя {guest_name} ({nights} ноч.)."

async def view_reviews() -> str:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(f"SELECT rating, review_text FROM {REVIEWS_TABLE}")
        rows = await cursor.fetchall()
        if not rows:
            return "Отзывов пока нет."
        return "\n".join([f"Оценка {r[0]}/5: {r[1]}" for r in rows])

async def write_reviews(rating: int, review_text: str) -> str:
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            f"INSERT INTO {REVIEWS_TABLE} (rating, review_text) VALUES (?, ?)",
            (rating, review_text)
        )
        await db.commit()
        return "Спасибо! Ваш отзыв сохранён в базу данных."
