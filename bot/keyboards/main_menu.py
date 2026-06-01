"""
Клавиатуры главного меню.
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """
    Создает клавиатуру главного меню.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура главного меню
    """
    keyboard = [
        [
            InlineKeyboardButton(
                text="🔍 Анализ симптомов",
                callback_data="analyze_symptoms"
            )
        ],
        [
            InlineKeyboardButton(
                text="📅 Запись на прием",
                callback_data="make_appointment"
            )
        ],
        [
            InlineKeyboardButton(
                text="ℹ️ Справка",
                callback_data="help"
            )
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_animal_type_keyboard() -> InlineKeyboardMarkup:
    """
    Создает клавиатуру выбора типа животного.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура выбора типа животного
    """
    keyboard = [
        [
            InlineKeyboardButton(text="🐕 Собака", callback_data="animal_dog"),
            InlineKeyboardButton(text="🐱 Кошка", callback_data="animal_cat")
        ],
        [
            InlineKeyboardButton(text="🐰 Кролик", callback_data="animal_rabbit"),
            InlineKeyboardButton(text="🐹 Хомяк", callback_data="animal_hamster")
        ],
        [
            InlineKeyboardButton(text="🐦 Птица", callback_data="animal_bird"),
            InlineKeyboardButton(text="🐢 Рептилия", callback_data="animal_reptile")
        ],
        [
            InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_back_to_main_keyboard() -> InlineKeyboardMarkup:
    """
    Создает клавиатуру с кнопкой возврата в главное меню.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура с кнопкой "Назад"
    """
    keyboard = [
        [
            InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
