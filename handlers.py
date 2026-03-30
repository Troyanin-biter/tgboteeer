"""
Обработчики сообщений и callback-запросов.
FSM (машина состояний) используется для пошагового оформления заявки.
"""

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import ADMIN_ID
from services import SERVICES, get_service_by_id
from keyboards import (
    get_main_menu_keyboard,
    get_services_keyboard,
    get_service_inline_keyboard,
    get_cancel_keyboard,
)

# Создаём роутер
router = Router()


# ========================
# FSM — Состояния для оформления заявки
# ========================

class OrderState(StatesGroup):
    """Машина состояний для оформления заказа"""
    waiting_for_description = State()  # Ожидаем описание задачи от пользователя


# ========================
# ТЕКСТЫ
# ========================

WELCOME_TEXT = (
    "👋 <b>Добро пожаловать!</b>\n\n"
    "Я — бот помощник по продажам услуг<b> NYAMA SHOP</b>.\n\n"
    "Я предлагаю услуги:\n"
    "⚡ Оптимизация ПК\n"
    "🌐 Создание веб-сайтов\n"
    "🤖 Разработка Telegram ботов\n\n"
    "Выберите интересующий раздел в меню ниже 👇"
)

ABOUT_TEXT = (
    "ℹ️ <b>О нас</b>\n\n"
    "🏢 <b>NYAMA SHOP</b> — Создаю сайты, пишу ботов и оптимизирую ПК\n\n"
    "✅ Более 100+ выполненных услуг\n"
    "🎯 Делаю все так, чтобы система работала быстрее и плавнее\n\n"
)

REVIEWS_TEXT = (
    "⭐ <b>Отзывы наших клиентов</b>\n\n"
    "━━━━━━━━━━━━━━━\n"
    "👤 <b>Sssennleeges</b>\n"
    "⭐⭐⭐⭐⭐\n"
    "«Самый лучший тип которого я знаю, выполняет быстро и четко, профи в своем деле"
    "Рекомендую!»\n\n"
    "━━━━━━━━━━━━━━━\n"
    "👤 <b>Starboy</b>\n"
    "⭐⭐⭐⭐⭐\n"
    "«Все четко раньше было 100-120 фпс сейчас"
    "под 300 отдуши огромное спасибо @shtsht03\n\n"
    "━━━━━━━━━━━━━━━\n"
    "👤 <b>Кондрат</b>\n"
    "⭐⭐⭐⭐⭐\n"
    "«мне понравился диалог с данным человекам все показал всё объяснил на доступном и понятном языке"
    "раньше играл на эмуляторе от мса блюстакс были лаги просадки фпс и даже проскакивал пинг "
    "щас же такого нету фпс стал стабильным в районе 200-230 лаги пропали играть стало очень комфортна»\n\n"
    "━━━━━━━━━━━━━━━\n\n"
    "💬 Хотите оставить свой отзыв? Напишите нашему менеджеру!"
)

CONTACT_TEXT = (
    "📞 <b>Связаться с менеджером</b>\n\n"
    "Вы можете связаться с нами любым удобным способом:\n\n"
    "📱 Telegram: @shtsht03\n"
    "🕐 Время работы: Пн-Пт, 8:00 - 22:00 (МСК)\n\n"
    "Или просто выберите услугу и нажмите «Заказать» — "
    "мы сами свяжемся с вами!"
)


# ========================
# КОМАНДА /start
# ========================

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Обработка команды /start — приветствие и главное меню"""
    # Сбрасываем состояние, если пользователь был в процессе заказа
    await state.clear()
    await message.answer(
        text=WELCOME_TEXT,
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard()
    )


# ========================
# ГЛАВНОЕ МЕНЮ — обработка нажатий
# ========================

@router.message(F.text == "📋 Услуги")
async def show_services(message: Message, state: FSMContext):
    """Показать список услуг"""
    await state.clear()
    await message.answer(
        text="📋 <b>Наши услуги</b>\n\nВыберите интересующую услугу:",
        parse_mode="HTML",
        reply_markup=get_services_keyboard()
    )


@router.message(F.text == "ℹ️ О нас")
async def show_about(message: Message, state: FSMContext):
    """Раздел «О нас»"""
    await state.clear()
    await message.answer(
        text=ABOUT_TEXT,
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard()
    )


@router.message(F.text == "⭐ Отзывы")
async def show_reviews(message: Message, state: FSMContext):
    """Раздел «Отзывы»"""
    await state.clear()
    await message.answer(
        text=REVIEWS_TEXT,
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard()
    )


@router.message(F.text == "📞 Связаться с менеджером")
async def show_contact(message: Message, state: FSMContext):
    """Контакты менеджера"""
    await state.clear()
    await message.answer(
        text=CONTACT_TEXT,
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard()
    )


@router.message(F.text == "🔙 Назад в меню")
async def back_to_menu(message: Message, state: FSMContext):
    """Возврат в главное меню"""
    await state.clear()
    await message.answer(
        text="🏠 <b>Главное меню</b>\n\nВыберите раздел:",
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard()
    )


# ========================
# ВЫБОР КОНКРЕТНОЙ УСЛУГИ
# ========================

@router.message(F.text.in_([s["name"] for s in SERVICES]))
async def show_service_details(message: Message, state: FSMContext):
    """
    Показать описание выбранной услуги.
    Фильтруем по названиям из каталога SERVICES.
    """
    await state.clear()

    # Находим услугу по названию кнопки
    service = None
    for s in SERVICES:
        if s["name"] == message.text:
            service = s
            break

    if not service:
        await message.answer("❌ Услуга не найдена.")
        return

    await message.answer(
        text=service["description"],
        parse_mode="HTML",
        reply_markup=get_service_inline_keyboard(service["id"])
    )


# ========================
# INLINE CALLBACK — Заказать / Уточнить цену / Назад
# ========================

@router.callback_query(F.data.startswith("order_"))
async def process_order(callback: CallbackQuery, state: FSMContext):
    """Пользователь нажал «Заказать» — запускаем FSM"""
    service_id = callback.data.replace("order_", "")
    service = get_service_by_id(service_id)

    if not service:
        await callback.answer("❌ Услуга не найдена", show_alert=True)
        return

    # Сохраняем выбранную услугу в состояние FSM
    await state.update_data(selected_service=service)
    # Переводим пользователя в состояние ожидания описания
    await state.set_state(OrderState.waiting_for_description)

    await callback.message.answer(
        text=(
            f"📝 <b>Оформление заказа</b>\n\n"
            f"Услуга: <b>{service['short_name']}</b>\n\n"
            f"Пожалуйста, опишите вашу задачу или пожелания.\n"
            f"Напишите всё, что считаете важным — это поможет "
            f"нам подготовить точную оценку.\n\n"
            f"✏️ <i>Введите описание задачи:</i>"
        ),
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data.startswith("price_"))
async def process_price_inquiry(callback: CallbackQuery, bot: Bot):
    """Пользователь нажал «Уточнить цену» — отправляем запрос админу"""
    service_id = callback.data.replace("price_", "")
    service = get_service_by_id(service_id)

    if not service:
        await callback.answer("❌ Услуга не найдена", show_alert=True)
        return

    user = callback.from_user
    username = f"@{user.username}" if user.username else "не указан"

    # Уведомляем администратора
    admin_text = (
        "💰 <b>Запрос на уточнение цены</b>\n\n"
        f"━━━━━━━━━━━━━━━\n"
        f"👤 Клиент: {user.full_name}\n"
        f"📱 Username: {username}\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"━━━━━━━━━━━━━━━\n"
        f"📋 Услуга: <b>{service['short_name']}</b>\n"
        f"━━━━━━━━━━━━━━━\n\n"
        f"💬 Клиент хочет уточнить стоимость."
    )

    try:
        await bot.send_message(
            chat_id=ADMIN_ID,
            text=admin_text,
            parse_mode="HTML"
        )
        await callback.message.answer(
            text=(
                "✅ <b>Запрос отправлен!</b>\n\n"
                "Наш менеджер свяжется с вами в ближайшее время "
                "и сообщит точную стоимость.\n\n"
                "⏱ Обычно мы отвечаем в течение 30 минут."
            ),
            parse_mode="HTML",
            reply_markup=get_main_menu_keyboard()
        )
    except Exception as e:
        await callback.message.answer(
            text="❌ Произошла ошибка при отправке запроса. Попробуйте позже.",
            reply_markup=get_main_menu_keyboard()
        )
        print(f"Ошибка отправки админу: {e}")

    await callback.answer()


@router.callback_query(F.data == "back_to_services")
async def back_to_services(callback: CallbackQuery, state: FSMContext):
    """Возврат к списку услуг из инлайн-кнопки"""
    await state.clear()
    await callback.message.answer(
        text="📋 <b>Наши услуги</b>\n\nВыберите интересующую услугу:",
        parse_mode="HTML",
        reply_markup=get_services_keyboard()
    )
    await callback.answer()


# ========================
# FSM — Обработка описания задачи и отправка заявки
# ========================

@router.message(OrderState.waiting_for_description, F.text == "❌ Отменить")
async def cancel_order(message: Message, state: FSMContext):
    """Отмена оформления заказа"""
    await state.clear()
    await message.answer(
        text="❌ <b>Заказ отменён</b>\n\nВы вернулись в главное меню.",
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard()
    )


@router.message(OrderState.waiting_for_description, F.text)
async def process_order_description(message: Message, state: FSMContext, bot: Bot):
    """
    Получаем описание задачи от пользователя и пересылаем заявку администратору.
    """
    # Получаем данные из FSM
    data = await state.get_data()
    service = data.get("selected_service")

    if not service:
        await state.clear()
        await message.answer(
            text="❌ Произошла ошибка. Попробуйте заново.",
            reply_markup=get_main_menu_keyboard()
        )
        return

    user = message.from_user
    username = f"@{user.username}" if user.username else "не указан"
    description = message.text

    # ---- Формируем заявку для администратора ----
    admin_text = (
        "🔔 <b>НОВАЯ ЗАЯВКА!</b>\n\n"
        f"━━━━━━━━━━━━━━━\n"
        f"👤 <b>Клиент:</b> {user.full_name}\n"
        f"📱 <b>Username:</b> {username}\n"
        f"🆔 <b>ID:</b> <code>{user.id}</code>\n"
        f"━━━━━━━━━━━━━━━\n"
        f"📋 <b>Услуга:</b> {service['short_name']}\n"
        f"💰 <b>Цена:</b> {service['price']}\n"
        f"━━━━━━━━━━━━━━━\n"
        f"📝 <b>Описание задачи:</b>\n"
        f"<i>{description}</i>\n"
        f"━━━━━━━━━━━━━━━"
    )

    try:
        # Отправляем заявку администратору
        await bot.send_message(
            chat_id=ADMIN_ID,
            text=admin_text,
            parse_mode="HTML"
        )

        # Подтверждение пользователю
        await message.answer(
            text=(
                "✅ <b>Заявка успешно отправлена!</b>\n\n"
                f"📋 Услуга: <b>{service['short_name']}</b>\n"
                f"📝 Описание: <i>{description[:100]}{'...' if len(description) > 100 else ''}</i>\n\n"
                "Наш менеджер свяжется с вами в ближайшее время.\n"
                "⏱ Среднее время ответа: <b>15-30 минут</b>\n\n"
                "Спасибо, что выбрали нас! 🙏"
            ),
            parse_mode="HTML",
            reply_markup=get_main_menu_keyboard()
        )

    except Exception as e:
        await message.answer(
            text=(
                "❌ <b>Ошибка</b>\n\n"
                "Не удалось отправить заявку. Пожалуйста, "
                "попробуйте позже или свяжитесь с менеджером напрямую."
            ),
            parse_mode="HTML",
            reply_markup=get_main_menu_keyboard()
        )
        print(f"Ошибка отправки заявки админу: {e}")

    # Очищаем состояние FSM
    await state.clear()


@router.message(OrderState.waiting_for_description)
async def process_invalid_description(message: Message):
    """Обработка не-текстовых сообщений при вводе описания"""
    await message.answer(
        text="⚠️ Пожалуйста, отправьте текстовое описание вашей задачи.",
        parse_mode="HTML"
    )


# ========================
# ОБРАБОТКА НЕИЗВЕСТНЫХ СООБЩЕНИЙ
# ========================

@router.message()
async def handle_unknown(message: Message, state: FSMContext):
    """Обработка любых непредусмотренных сообщений"""
    await message.answer(
        text=(
            "🤔 Я не понимаю эту команду.\n\n"
            "Воспользуйтесь кнопками меню ниже 👇\n"
            "Или нажмите /start для перезапуска."
        ),
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard()
    )