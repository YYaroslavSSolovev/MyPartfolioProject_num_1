"""
Конфигурация бота.
Загружает переменные окружения и хранит настройки.
"""
import os
from dotenv import load_dotenv

# Загружаем переменные из .env файла
load_dotenv()

# Токен бота от @BotFather
BOT_TOKEN: str = os.getenv("BOT_TOKEN")

# Telegram ID администратора
ADMIN_ID: int = int(os.getenv("ADMIN_ID"))

# Информация о компании (легко изменить под любой бизнес)
COMPANY_INFO: dict = {
    "name": "ООО «Ваша Компания»",
    "phone": "+7 (999) 123-45-67",
    "address": "г. Москва, ул. Примерная, д. 1",
    "hours": "Пн-Пт 9:00-18:00"
}