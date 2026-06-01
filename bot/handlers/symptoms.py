"""
Обработчик анализа симптомов.
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from services.api_client import APIClient
from config.settings import settings

router = Router()


class SymptomsForm(StatesGroup):
    """Состояния для формы анализа симптомов."""
    waiting_for_name = State()
    waiting_for_phone = State()
    waiting_for_animal_type = State()
    waiting_for_animal_name = State()
    waiting_for_symptoms = State()


@router.callback_query(F.data == "analyze_symptoms")
async def start_symptoms_analysis(callback: CallbackQuery, state: FSMContext):
    """
    Начало анализа симптомов.
    
    Args:
        callback: Callback запрос
        state: Состояние FSM
    """
    await state.set_state(SymptomsForm.waiting_for_name)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 Назад", callback_data="main_menu")]
    ])
    
    await callback.message.edit_text(
        f"{settings.SYMPTOMS_ANALYSIS_MESSAGE}\n"
        "1️⃣ Введите ваше имя:",
        reply_markup=keyboard
    )
    await callback.answer()


@router.message(SymptomsForm.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
    """
    Обработка введенного имени.
    
    Args:
        message: Сообщение от пользователя
        state: Состояние FSM
    """
    await state.update_data(name=message.text)
    await state.set_state(SymptomsForm.waiting_for_phone)
    
    await message.answer("2️⃣ Введите ваш номер телефона:")


@router.message(SymptomsForm.waiting_for_phone)
async def process_phone(message: Message, state: FSMContext):
    """
    Обработка введенного телефона.
    
    Args:
        message: Сообщение от пользователя
        state: Состояние FSM
    """
    await state.update_data(phone=message.text)
    await state.set_state(SymptomsForm.waiting_for_animal_type)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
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
        [InlineKeyboardButton(text="Другое", callback_data="animal_other")]
    ])
    
    await message.answer("3️⃣ Выберите вид животного:", reply_markup=keyboard)


@router.callback_query(F.data.startswith("animal_"), SymptomsForm.waiting_for_animal_type)
async def process_animal_type(callback: CallbackQuery, state: FSMContext):
    """
    Обработка выбранного вида животного.
    
    Args:
        callback: Callback запрос
        state: Состояние FSM
    """
    animal_types = {
        "animal_dog": "Собака",
        "animal_cat": "Кошка",
        "animal_rabbit": "Кролик",
        "animal_hamster": "Хомяк",
        "animal_bird": "Птица",
        "animal_reptile": "Рептилия",
        "animal_other": "Другое"
    }
    
    animal_type = animal_types.get(callback.data, "Другое")
    await state.update_data(animal_type=animal_type)
    await state.set_state(SymptomsForm.waiting_for_animal_name)
    
    await callback.message.edit_text("4️⃣ Введите кличку животного (или напишите 'нет', если клички нет):")
    await callback.answer()


@router.message(SymptomsForm.waiting_for_animal_name)
async def process_animal_name(message: Message, state: FSMContext):
    """
    Обработка введенной клички животного.
    
    Args:
        message: Сообщение от пользователя
        state: Состояние FSM
    """
    animal_name = message.text if message.text.lower() not in ['нет', 'no', 'н'] else None
    await state.update_data(animal_name=animal_name)
    await state.set_state(SymptomsForm.waiting_for_symptoms)
    
    await message.answer(
        "5️⃣ Опишите симптомы вашего питомца подробно:\n\n"
        "Примеры:\n"
        "• Не ест уже 2 дня\n"
        "• Кашляет, особенно ночью\n"
        "• Вялый, не играет\n"
        "• Рвота после еды\n"
        "• Изменения в поведении"
    )


@router.message(SymptomsForm.waiting_for_symptoms)
async def process_symptoms(message: Message, state: FSMContext):
    """
    Обработка введенных симптомов и отправка на анализ.
    
    Args:
        message: Сообщение от пользователя
        state: Состояние FSM
    """
    data = await state.get_data()
    await state.clear()
    
    # Отправка запроса на анализ
    await message.answer("🔍 Анализирую симптомы... Пожалуйста, подождите.")
    
    try:
        api_client = APIClient()
        response = await api_client.analyze_symptoms(
            name=data['name'],
            phone=data['phone'],
            animal_type=data['animal_type'],
            animal_name=data.get('animal_name'),
            symptoms=message.text
        )
        
        # Отправка результата анализа
        analysis_text = f"""
🔍 **Результат анализа симптомов**

**Животное:** {data['animal_type']} {data.get('animal_name', '')}
**Симптомы:** {message.text}

**Анализ ветеринара:**
{response['ai_analysis']}

---
*Анализ проведен с помощью ИИ на основе ветеринарной базы знаний.*
        """
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="📅 Записаться на прием", callback_data="make_appointment"),
                InlineKeyboardButton(text="🔍 Новый анализ", callback_data="analyze_symptoms")
            ],
            [InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")]
        ])
        
        await message.answer(analysis_text, reply_markup=keyboard, parse_mode="Markdown")
        
    except Exception as e:
        error_text = f"""
❌ Произошла ошибка при анализе симптомов.

Попробуйте еще раз или обратитесь к ветеринару напрямую.

Ошибка: {str(e)}
        """
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="🔍 Попробовать снова", callback_data="analyze_symptoms"),
                InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")
            ]
        ])
        
        await message.answer(error_text, reply_markup=keyboard)
