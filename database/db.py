"""
Модуль для работы с базой данных SQLite.
Все операции асинхронные через aiosqlite.
"""
import aiosqlite
from datetime import datetime, timedelta

# Путь к файлу базы данных
DB_PATH = "database/applications.db"


async def init_db() -> None:
    """
    Инициализация базы данных.
    Создаёт таблицу applications если её нет.
    Вызывается при запуске бота.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'new',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()


async def add_application(
        user_id: int,
        username: str,
        name: str,
        phone: str,
        description: str
) -> int:
    """
    Добавляет новую заявку в базу данных.

    Returns:
        ID созданной заявки
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            INSERT INTO applications (user_id, username, name, phone, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, username, name, phone, description)
        )
        await db.commit()
        return cursor.lastrowid


async def get_user_applications(user_id: int) -> list:
    """
    Получает все заявки конкретного пользователя.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT * FROM applications
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user_id,)
        )
        return await cursor.fetchall()


async def get_new_applications() -> list:
    """
    Получает все заявки со статусом 'new'.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT * FROM applications
            WHERE status = 'new'
            ORDER BY created_at DESC
            """
        )
        return await cursor.fetchall()


async def get_all_applications() -> list:
    """
    Получает все заявки (для выгрузки в Excel).
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT * FROM applications
            ORDER BY created_at DESC
            """
        )
        return await cursor.fetchall()


async def get_application_by_id(app_id: int) -> tuple | None:
    """
    Получает заявку по её ID.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT * FROM applications WHERE id = ?",
            (app_id,)
        )
        return await cursor.fetchone()


async def update_application_status(app_id: int, status: str) -> None:
    """
    Обновляет статус заявки.

    Args:
        app_id: ID заявки
        status: Новый статус ('new', 'accepted', 'rejected')
    """
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE applications SET status = ? WHERE id = ?",
            (status, app_id)
        )
        await db.commit()


async def get_statistics() -> dict:
    """
    Получает базовую статистику по заявкам.

    ⚠️ ДЕМО-ВЕРСИЯ — упрощённая статистика.

    Полная версия включает:
    - Подсчёт по всем статусам (new, accepted, rejected)
    - Статистика за произвольный период
    - Динамика по дням/неделям/месяцам
    - Средний чек обработки заявок
    - Конверсия принятия/отклонения
    - Топ-категории заявок
    - График активности по часам
    """
    async with aiosqlite.connect(DB_PATH) as db:
        # Только общее количество
        cursor = await db.execute("SELECT COUNT(*) FROM applications")
        total = (await cursor.fetchone())[0]

        return {
            "total": total,
            "new": 0,  # Вырезано в демо
            "accepted": 0,  # Вырезано в демо
            "rejected": 0,  # Вырезано в демо
            "today": 0,  # Вырезано в демо
            "week": 0,  # Вырезано в демо
        }