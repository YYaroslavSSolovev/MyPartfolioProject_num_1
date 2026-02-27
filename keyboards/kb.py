"""
Клавиатуры для бота.
Тексты кнопок вынесены в константы для переиспользования в хендлерах.
"""

from aiogram.types import (
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

# ==================== КОНСТАНТЫ КНОПОК ====================

# Тексты кнопок главного меню пользователя
BTN_NEW_APPLICATION = "📝 Оставить заявку"
BTN_MY_APPLICATIONS = "📋 Мои заявки"
BTN_ABOUT_COMPANY = "ℹ️ О компании"

# Кнопка отмены (используется в FSM)
BTN_CANCEL = "❌ Отмена"

# Тексты кнопок меню администратора
BTN_ALL_NEW_APPS = "📊 Все новые заявки"
BTN_STATISTICS = "📈 Статистика"
BTN_EXPORT_EXCEL = "📤 Выгрузить в Excel"
BTN_USER_MENU = "👤 Меню пользователя"

# Тексты inline-кнопок (для решения по заявке)
BTN_ACCEPT = "✅ Принять"
BTN_REJECT = "❌ Отклонить"


# ==================== REPLY-КЛАВИАТУРЫ ====================

def user_main_kb() -> ReplyKeyboardMarkup:
    """
    Главное меню пользователя.
    Показывается после /start и при возврате в меню.
    """
    keyboard = [
        [KeyboardButton(text=BTN_NEW_APPLICATION)],
        [KeyboardButton(text=BTN_MY_APPLICATIONS)],
        [KeyboardButton(text=BTN_ABOUT_COMPANY)]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def admin_main_kb() -> ReplyKeyboardMarkup:
    """
    ⚠️ ДЕМО-ВЕРСИЯ
    Админ-панель урезана для публичной демонстрации.

    Полная версия включает кнопки:
    - 📊 Все новые заявки (с фильтрацией)
    - 📈 Детальная статистика (расширенная)
    - 📤 Выгрузить в Excel (с форматированием)
    - 🔔 Настройки уведомлений
    - 👥 Управление правами доступа
    - ⚙️ Настройки бота
    """
    keyboard = [
        [KeyboardButton(text="⚠️ Демо-версия — функционал ограничен")],
        [KeyboardButton(text=BTN_USER_MENU)]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def cancel_kb() -> ReplyKeyboardMarkup:
    """
    Клавиатура с кнопкой отмены.
    Используется на всех шагах FSM.
    """
    keyboard = [
        [KeyboardButton(text=BTN_CANCEL)]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def remove_kb() -> ReplyKeyboardRemove:
    """
    Удаляет Reply-клавиатуру.
    Используется когда нужно убрать кнопки.
    """
    return ReplyKeyboardRemove()


# ==================== INLINE-КЛАВИАТУРЫ ====================

def app_decision_kb(app_id: int) -> InlineKeyboardMarkup:
    """
    Inline-клавиатура для принятия решения по заявке.
    Отправляется админу вместе с уведомлением о новой заявке.

    Args:
        app_id: ID заявки для формирования callback_data

    Callback data:
        - accept_{app_id} — при нажатии "Принять"
        - reject_{app_id} — при нажатии "Отклонить"
    """
    keyboard = [
        [
            InlineKeyboardButton(
                text=BTN_ACCEPT,
                callback_data=f"accept_{app_id}"
            ),
            InlineKeyboardButton(
                text=BTN_REJECT,
                callback_data=f"reject_{app_id}"
            )
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)