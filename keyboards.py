"""
Клавиатуры бота: главное меню, меню услуг, инлайн-кнопки для каждой услуги.
"""

from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from services import SERVICES


# ========================
# REPLY-КЛАВИАТУРЫ (нижнее меню)
# ========================

def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Услуги"), KeyboardButton(text="ℹ️ О нас")],
            [KeyboardButton(text="⭐ Отзывы"), KeyboardButton(text="📞 Связаться с менеджером")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите пункт меню..."
    )
    return keyboard


def get_services_keyboard() -> ReplyKeyboardMarkup:
    """Меню со списком услуг + кнопка «Назад»"""
    buttons = []
    # Каждая услуга — отдельная кнопка
    for service in SERVICES:
        buttons.append([KeyboardButton(text=service["name"])])
    # Кнопка возврата
    buttons.append([KeyboardButton(text="🔙 Назад в меню")])

    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        input_field_placeholder="Выберите услугу..."
    )
    return keyboard


def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """Клавиатура с кнопкой отмены (используется при вводе заявки)"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❌ Отменить")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Опишите вашу задачу..."
    )
    return keyboard


# ========================
# INLINE-КЛАВИАТУРЫ
# ========================

def get_service_inline_keyboard(service_id: str) -> InlineKeyboardMarkup:
    """Инлайн-кнопки для конкретной услуги: Заказать / Уточнить цену / Назад"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📝 Заказать",
                    callback_data=f"order_{service_id}"
                ),
                InlineKeyboardButton(
                    text="💬 Уточнить цену",
                    callback_data=f"price_{service_id}"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🔙 К списку услуг",
                    callback_data="back_to_services"
                ),
            ],
        ]
    )
    return keyboard


def get_confirm_keyboard() -> InlineKeyboardMarkup:
    """Подтверждение отправки заявки"""
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Отправить", callback_data="confirm_order"),
                InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_order"),
            ]
        ]
    )
    return keyboard