import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN
from database.db import init_db
from handlers import user, admin


# ==================== НАСТРОЙКА ЛОГИРОВАНИЯ ====================

def setup_logging():
    """
    Настройка логирования.
    Логи выводятся в консоль с временем и уровнем важности.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )


# Создаём логгер для этого модуля
logger = logging.getLogger(__name__)


# ==================== ГЛАВНАЯ ФУНКЦИЯ ====================

async def main():
    """
    Главная функция запуска бота.

    Последовательность:
    1. Настройка логирования
    2. Создание Bot и Dispatcher
    3. Инициализация базы данных
    4. Подключение роутеров
    5. Запуск polling
    """

    # Настраиваем логирование
    setup_logging()
    logger.info("=" * 50)
    logger.info("Запуск бота...")

    # Создаём бота с настройками по умолчанию
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    # Создаём диспетчер с хранилищем для FSM
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Инициализируем базу данных
    try:
        await init_db()
        logger.info("✅ База данных инициализирована")
    except Exception as e:
        logger.error(f"❌ Ошибка инициализации БД: {e}")
        return

    # Подключаем роутеры (порядок важен!)
    # Сначала user — общие команды
    # Потом admin — специфичные для админа
    dp.include_router(user.router)
    dp.include_router(admin.router)
    logger.info("✅ Роутеры подключены")

    # Удаляем webhook если был настроен
    # drop_pending_updates=True — игнорируем старые сообщения
    await bot.delete_webhook(drop_pending_updates=True)

    # Запускаем polling
    logger.info("✅ Бот запущен и готов к работе!")
    logger.info("Для остановки нажмите Ctrl+C")
    logger.info("=" * 50)

    try:
        # allowed_updates — автоматически определяет какие события нужны
        await dp.start_polling(
            bot,
            allowed_updates=dp.resolve_used_update_types()
        )
    finally:
        # Корректно закрываем сессию при завершении
        await bot.session.close()
        logger.info("Сессия бота закрыта")


# ==================== ТОЧКА ВХОДА ====================

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("⛔ Бот остановлен пользователем (Ctrl+C)")
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        sys.exit(1)