"""
Обработчик команды /start и главного меню.
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart, Command

from config.settings import settings

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message):
    """
    Обработчик команды /start.
    
    Args:
        message: Сообщение от пользователя
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔍 Анализ симптомов", callback_data="analyze_symptoms"),
            InlineKeyboardButton(text="📅 Запись на прием", callback_data="make_appointment")
        ],
        [
            InlineKeyboardButton(text="📊 Мои данные", callback_data="my_data"),
            InlineKeyboardButton(text="ℹ️ О клинике", callback_data="about_clinic")
        ]
    ])
    
    await message.answer(
        settings.WELCOME_MESSAGE,
        reply_markup=keyboard
    )


@router.message(Command("menu"))
async def menu_handler(message: Message):
    """
    Обработчик команды /menu.
    
    Args:
        message: Сообщение от пользователя
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔍 Анализ симптомов", callback_data="analyze_symptoms"),
            InlineKeyboardButton(text="📅 Запись на прием", callback_data="make_appointment")
        ],
        [
            InlineKeyboardButton(text="📊 Мои данные", callback_data="my_data"),
            InlineKeyboardButton(text="ℹ️ О клинике", callback_data="about_clinic")
        ]
    ])
    
    await message.answer(
        settings.MAIN_MENU_MESSAGE,
        reply_markup=keyboard
    )


@router.callback_query(F.data == "main_menu")
async def main_menu_callback(callback: CallbackQuery):
    """
    Обработчик возврата в главное меню.
    
    Args:
        callback: Callback запрос
    """
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔍 Анализ симптомов", callback_data="analyze_symptoms"),
            InlineKeyboardButton(text="📅 Запись на прием", callback_data="make_appointment")
        ],
        [
            InlineKeyboardButton(text="📊 Мои данные", callback_data="my_data"),
            InlineKeyboardButton(text="ℹ️ О клинике", callback_data="about_clinic")
        ]
    ])
    
    await callback.message.edit_text(
        settings.MAIN_MENU_MESSAGE,
        reply_markup=keyboard
    )
    await callback.answer()


@router.callback_query(F.data == "about_clinic")
async def about_clinic_callback(callback: CallbackQuery):
    """
    Обработчик информации о клинике.
    
    Args:
        callback: Callback запрос
    """
    about_text = """
🏥 О нашей ветеринарной клинике

Мы предоставляем полный спектр ветеринарных услуг:
• Диагностика и лечение
• Хирургические операции
• Вакцинация
• Стоматология
• Груминг

🕒 Режим работы: 9:00 - 18:00 (ежедневно)
📞 Телефон: +7 (XXX) XXX-XX-XX
📍 Адрес: г. Москва, ул. Ветеринарная, д. 1

Наши специалисты имеют многолетний опыт работы с различными видами животных.
    """
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
    ])
    
    await callback.message.edit_text(
        about_text,
        reply_markup=keyboard
    )
    await callback.answer()