"""
Обработчик записи на прием.
"""

from datetime import date, time
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from services.api_client import APIClient
from config.settings import settings

router = Router()


class AppointmentForm(StatesGroup):
    """Состояния для формы записи на прием."""
    waiting_for_client_id = State()
    waiting_for_date_selection = State()
    waiting_for_time_selection = State()


@router.callback_query(F.data == "make_appointment")
async def start_appointment_booking(callback: CallbackQuery, state: FSMContext):
    """
    Начало процесса записи на прием.
    
    Args:
        callback: Callback запрос
        state: Состояние FSM
    """
    await state.set_state(AppointmentForm.waiting_for_client_id)
    
    # Сохраняем ID пользователя Telegram
    # В реальном приложении client_id будет получен из базы данных
    # после анализа симптомов
    user_id = callback.from_user.id
    await state.update_data(client_id=user_id)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
    ])
    
    await callback.message.edit_text(
        f"{settings.APPOINTMENT_MESSAGE}\n"
        "Загружаю доступные даты...",
        reply_markup=keyboard
    )
    await callback.answer()
    
    # Получаем доступные даты
    await show_available_dates(callback, state)


async def show_available_dates(callback: CallbackQuery, state: FSMContext):
    """
    Показать доступные даты для записи.
    
    Args:
        callback: Callback запрос
        state: Состояние FSM
    """
    try:
        api_client = APIClient()
        available_appointments = await api_client.get_available_appointments()
        
        if not available_appointments:
            await callback.message.edit_text(
                "❌ К сожалению, нет доступных дат для записи.\n"
                "Попробуйте позже или обратитесь к администратору.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
                ])
            )
            return
        
        # Создаем кнопки для дат (показываем только первые 5 дат)
        date_buttons = []
        for i, appointment in enumerate(available_appointments[:5]):
            date_str = appointment['date']
            date_buttons.append([
                InlineKeyboardButton(
                    text=f"📅 {date_str}",
                    callback_data=f"select_date_{date_str}"
                )
            ])
        
        date_buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=date_buttons)
        
        await callback.message.edit_text(
            "📅 Выберите дату для записи:",
            reply_markup=keyboard
        )
        
        await state.set_state(AppointmentForm.waiting_for_date_selection)
        
    except Exception as e:
        await callback.message.edit_text(
            f"❌ Ошибка при получении доступных дат: {str(e)}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
            ])
        )


@router.callback_query(F.data.startswith("select_date_"), AppointmentForm.waiting_for_date_selection)
async def process_date_selection(callback: CallbackQuery, state: FSMContext):
    """
    Обработка выбора даты.
    
    Args:
        callback: Callback запрос
        state: Состояние FSM
    """
    selected_date = callback.data.replace("select_date_", "")
    await state.update_data(selected_date=selected_date)
    
    try:
        api_client = APIClient()
        available_appointments = await api_client.get_available_appointments()
        
        # Находим доступные времена для выбранной даты
        selected_appointment = None
        for appointment in available_appointments:
            if appointment['date'] == selected_date:
                selected_appointment = appointment
                break
        
        if not selected_appointment or not selected_appointment['available_times']:
            await callback.message.edit_text(
                "❌ На выбранную дату нет доступного времени.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 Выбрать другую дату", callback_data="make_appointment")]
                ])
            )
            return
        
        # Создаем кнопки для времени
        time_buttons = []
        for time_slot in selected_appointment['available_times'][:8]:  # Показываем первые 8 времен
            time_buttons.append([
                InlineKeyboardButton(
                    text=f"🕐 {time_slot}",
                    callback_data=f"select_time_{time_slot}"
                )
            ])
        
        time_buttons.append([InlineKeyboardButton(text="🔙 Выбрать другую дату", callback_data="make_appointment")])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=time_buttons)
        
        await callback.message.edit_text(
            f"🕐 Выберите время для записи на {selected_date}:",
            reply_markup=keyboard
        )
        
        await state.set_state(AppointmentForm.waiting_for_time_selection)
        await callback.answer()
        
    except Exception as e:
        await callback.message.edit_text(
            f"❌ Ошибка при получении доступного времени: {str(e)}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
            ])
        )


@router.callback_query(F.data.startswith("select_time_"), AppointmentForm.waiting_for_time_selection)
async def process_time_selection(callback: CallbackQuery, state: FSMContext):
    """
    Обработка выбора времени и создание записи.
    
    Args:
        callback: Callback запрос
        state: Состояние FSM
    """
    selected_time = callback.data.replace("select_time_", "")
    data = await state.get_data()
    await state.clear()
    
    try:
        api_client = APIClient()
        
        # Создаем запись на прием
        appointment = await api_client.create_appointment(
            client_id=data['client_id'],
            appointment_date=data['selected_date'],
            appointment_time=selected_time,
            notes="Запись через Telegram-бота"
        )
        
        success_text = f"""
✅ **Запись на прием успешно создана!**

📅 **Дата:** {data['selected_date']}
🕐 **Время:** {selected_time}
🆔 **Номер записи:** {appointment['id']}

📞 **Важно:** Сохраните номер записи для справок.

Мы свяжемся с вами для подтверждения записи.
        """
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="📅 Новая запись", callback_data="make_appointment"),
                InlineKeyboardButton(text="🔍 Анализ симптомов", callback_data="analyze_symptoms")
            ],
            [InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")]
        ])
        
        await callback.message.edit_text(success_text, reply_markup=keyboard, parse_mode="Markdown")
        await callback.answer()
        
    except Exception as e:
        error_text = f"""
❌ **Ошибка при создании записи**

Не удалось создать запись на прием.

**Ошибка:** {str(e)}

Попробуйте еще раз или обратитесь к администратору.
        """
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="🔄 Попробовать снова", callback_data="make_appointment"),
                InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")
            ]
        ])
        
        await callback.message.edit_text(error_text, reply_markup=keyboard, parse_mode="Markdown")
        await callback.answer()