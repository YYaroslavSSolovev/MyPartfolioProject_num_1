"""
Хендлеры для обычных пользователей.

Функционал:
- Команда /start (приветствие)
- Создание заявки через FSM (имя → телефон → описание)
- Просмотр своих заявок
- Информация о компании
- Отмена действия на любом шаге
"""

from aiogram import Router, F, Bot
from aiogram.filters import Command, StateFilter
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from keyboards.kb import (
    user_main_kb,
    cancel_kb,
    app_decision_kb,
    BTN_NEW_APPLICATION,
    BTN_MY_APPLICATIONS,
    BTN_ABOUT_COMPANY,
    BTN_CANCEL
)
from database.db import add_application, get_user_applications
from config import COMPANY_INFO, ADMIN_ID

# Создаём роутер для пользовательских хендлеров
router = Router(name="user")


# ==================== FSM СОСТОЯНИЯ ====================

class ApplicationForm(StatesGroup):
    """
    Машина состояний для создания заявки.

    Пользователь проходит 3 шага:
    1. waiting_name — ввод имени
    2. waiting_phone — ввод телефона
    3. waiting_description — ввод описания
    """
    waiting_name = State()
    waiting_phone = State()
    waiting_description = State()


# ==================== КОМАНДА /START ====================

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    """
    Обработчик команды /start.
    Сбрасывает FSM (если был в процессе) и показывает главное меню.
    """
    # Сбрасываем состояние если пользователь был в процессе заполнения
    await state.clear()

    await message.answer(
        text=(
            f"👋 <b>Добро пожаловать!</b>\n\n"
            f"Я бот компании <b>{COMPANY_INFO['name']}</b>.\n"
            f"Помогу вам оставить заявку или узнать информацию о нас.\n\n"
            f"Выберите действие:"
        ),
        reply_markup=user_main_kb()
    )


# ==================== ОТМЕНА ДЕЙСТВИЯ ====================

@router.message(F.text == BTN_CANCEL, StateFilter("*"))
async def cmd_cancel(message: Message, state: FSMContext):
    """
    Обработчик кнопки "Отмена".
    Работает на ЛЮБОМ шаге FSM (StateFilter("*") = любое состояние).
    """
    # Проверяем есть ли активное состояние
    current_state = await state.get_state()

    if current_state is None:
        # Нет активного состояния — нечего отменять
        await message.answer(
            text="🤷 Нечего отменять.",
            reply_markup=user_main_kb()
        )
        return

    # Сбрасываем состояние
    await state.clear()

    await message.answer(
        text="❌ Действие отменено.\n\nВыберите действие:",
        reply_markup=user_main_kb()
    )


# ==================== СОЗДАНИЕ ЗАЯВКИ: НАЧАЛО ====================

@router.message(F.text == BTN_NEW_APPLICATION)
async def start_application(message: Message, state: FSMContext):
    """
    Начало создания заявки.
    Устанавливает состояние waiting_name и просит ввести имя.
    """
    # Устанавливаем состояние "ожидание имени"
    await state.set_state(ApplicationForm.waiting_name)

    await message.answer(
        text=(
            "📝 <b>Создание заявки</b>\n\n"
            "Шаг 1 из 3: Введите ваше имя:"
        ),
        reply_markup=cancel_kb()
    )


# ==================== СОЗДАНИЕ ЗАЯВКИ: ИМЯ ====================

@router.message(ApplicationForm.waiting_name)
async def process_name(message: Message, state: FSMContext):
    """
    Обработка введённого имени.
    Валидирует, сохраняет в FSM и переходит к следующему шагу.
    """
    name = message.text.strip()

    # Валидация: имя не слишком короткое
    if len(name) < 2:
        await message.answer(
            text="⚠️ Имя слишком короткое. Введите настоящее имя:"
        )
        return

    # Валидация: имя не слишком длинное
    if len(name) > 100:
        await message.answer(
            text="⚠️ Имя слишком длинное. Введите покороче:"
        )
        return

    # Сохраняем имя в FSM-хранилище
    await state.update_data(name=name)

    # Переходим к следующему шагу
    await state.set_state(ApplicationForm.waiting_phone)

    await message.answer(
        text="📱 Шаг 2 из 3: Введите ваш номер телефона:",
        reply_markup=cancel_kb()
    )


# ==================== СОЗДАНИЕ ЗАЯВКИ: ТЕЛЕФОН ====================

@router.message(ApplicationForm.waiting_phone)
async def process_phone(message: Message, state: FSMContext):
    """
    Обработка введённого телефона.
    Валидирует, сохраняет в FSM и переходит к следующему шагу.
    """
    phone = message.text.strip()

    # Валидация: минимум 6 символов
    if len(phone) < 6:
        await message.answer(
            text="⚠️ Номер слишком короткий. Введите корректный номер:"
        )
        return

    # Валидация: содержит хотя бы 5 цифр
    digit_count = sum(1 for c in phone if c.isdigit())
    if digit_count < 5:
        await message.answer(
            text="⚠️ Некорректный номер телефона. Попробуйте ещё раз:"
        )
        return

    # Сохраняем телефон в FSM
    await state.update_data(phone=phone)

    # Переходим к следующему шагу
    await state.set_state(ApplicationForm.waiting_description)

    await message.answer(
        text="📋 Шаг 3 из 3: Опишите ваш вопрос или запрос:",
        reply_markup=cancel_kb()
    )


# ==================== СОЗДАНИЕ ЗАЯВКИ: ОПИСАНИЕ ====================

@router.message(ApplicationForm.waiting_description)
async def process_description(message: Message, state: FSMContext, bot: Bot):
    """
    Обработка описания заявки.
    Финальный шаг: сохраняет в БД и уведомляет админа.
    """
    description = message.text.strip()

    # Валидация: описание не слишком короткое
    if len(description) < 10:
        await message.answer(
            text="⚠️ Слишком короткое описание. Расскажите подробнее (минимум 10 символов):"
        )
        return

    # Валидация: описание не слишком длинное
    if len(description) > 1000:
        await message.answer(
            text="⚠️ Слишком длинное описание. Сократите до 1000 символов:"
        )
        return

    # Получаем все данные из FSM
    data = await state.get_data()
    name = data["name"]
    phone = data["phone"]

    # Получаем username пользователя (или "Нет username")
    username = message.from_user.username or "Нет username"

    # Сохраняем заявку в базу данных
    try:
        app_id = await add_application(
            user_id=message.from_user.id,
            username=username,
            name=name,
            phone=phone,
            description=description
        )
    except Exception as e:
        # Ошибка сохранения
        await message.answer(
            text="❌ Произошла ошибка при сохранении заявки. Попробуйте позже.",
            reply_markup=user_main_kb()
        )
        await state.clear()
        return

    # Очищаем состояние FSM
    await state.clear()

    # Отправляем подтверждение пользователю
    await message.answer(
        text=(
            f"✅ <b>Заявка №{app_id} создана!</b>\n\n"
            f"📋 <b>Ваши данные:</b>\n"
            f"👤 Имя: {name}\n"
            f"📱 Телефон: {phone}\n"
            f"📝 Описание: {description}\n\n"
            f"Мы свяжемся с вами в ближайшее время.\n"
            f"Спасибо за обращение!"
        ),
        reply_markup=user_main_kb()
    )

    # Отправляем уведомление админу с inline-кнопками
    try:
        await bot.send_message(
            chat_id=ADMIN_ID,
            text=(
                f"🔔 <b>Новая заявка №{app_id}</b>\n\n"
                f"👤 Имя: {name}\n"
                f"📱 Телефон: {phone}\n"
                f"📝 Описание: {description}\n\n"
                f"🆔 User ID: <code>{message.from_user.id}</code>\n"
                f"📎 Username: @{username}"
            ),
            reply_markup=app_decision_kb(app_id)
        )
    except Exception:
        # Не удалось отправить админу (возможно, неверный ADMIN_ID)
        pass


# ==================== МОИ ЗАЯВКИ ====================

@router.message(F.text == BTN_MY_APPLICATIONS)
async def show_my_applications(message: Message):
    """
    Показывает список всех заявок пользователя.
    """
    # Получаем заявки из БД
    applications = await get_user_applications(message.from_user.id)

    if not applications:
        await message.answer(
            text=(
                "📭 <b>У вас пока нет заявок.</b>\n\n"
                "Нажмите «📝 Оставить заявку» чтобы создать первую!"
            ),
            reply_markup=user_main_kb()
        )
        return

    # Словарь для красивого отображения статусов
    status_display = {
        "new": "🆕 Новая",
        "accepted": "✅ Принята",
        "rejected": "❌ Отклонена"
    }

    # Формируем текст со списком заявок
    text = f"📋 <b>Ваши заявки ({len(applications)}):</b>\n\n"

    for app in applications:
        # app: (id, user_id, username, name, phone, description, status, created_at)
        app_id = app[0]
        description = app[5]
        status = app[6]
        created_at = app[7]

        # Обрезаем длинное описание
        short_desc = description[:50] + "..." if len(description) > 50 else description

        # Получаем красивый статус
        status_text = status_display.get(status, status)

        text += (
            f"📌 <b>Заявка №{app_id}</b>\n"
            f"   Статус: {status_text}\n"
            f"   Дата: {created_at}\n"
            f"   Описание: {short_desc}\n\n"
        )

    await message.answer(text=text, reply_markup=user_main_kb())


# ==================== О КОМПАНИИ ====================

@router.message(F.text == BTN_ABOUT_COMPANY)
async def show_about_company(message: Message):
    """
    Показывает информацию о компании из config.py.
    """
    await message.answer(
        text=(
            f"🏢 <b>{COMPANY_INFO['name']}</b>\n\n"
            f"📞 Телефон: {COMPANY_INFO['phone']}\n"
            f"📍 Адрес: {COMPANY_INFO['address']}\n"
            f"🕐 Часы работы: {COMPANY_INFO['hours']}\n\n"
            f"Будем рады видеть вас!"
        ),
        reply_markup=user_main_kb()
    )