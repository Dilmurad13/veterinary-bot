"""
Обработчики диалога для анализа симптомов.
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from keyboards.main_menu import get_animal_type_keyboard, get_back_to_main_keyboard
from services.api_client import APIClient
import logging

router = Router()
logger = logging.getLogger(__name__)


class DialogStates(StatesGroup):
    """Состояния диалога."""
    waiting_for_name = State()
    waiting_for_phone = State()
    waiting_for_animal_type = State()
    waiting_for_symptoms = State()


@router.callback_query(F.data == "analyze_symptoms")
async def start_symptom_analysis(callback: CallbackQuery, state: FSMContext):
    """
    Начинает процесс анализа симптомов.
    
    Args:
        callback: Callback запрос
        state: Состояние FSM
    """
    await state.set_state(DialogStates.waiting_for_name)
    
    text = """
🔍 Анализ симптомов

Для начала анализа мне нужна некоторая информация о вас и вашем питомце.

Пожалуйста, введите ваше имя:
    """
    
    await callback.message.edit_text(
        text,
        reply_markup=get_back_to_main_keyboard()
    )
    await callback.answer()


@router.message(DialogStates.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
    """
    Обрабатывает введенное имя.
    
    Args:
        message: Сообщение от пользователя
        state: Состояние FSM
    """
    await state.update_data(name=message.text)
    await state.set_state(DialogStates.waiting_for_phone)
    
    text = """
📞 Введите ваш номер телефона:

Формат: +7XXXXXXXXXX или 8XXXXXXXXXX
    """
    
    await message.answer(text)


@router.message(DialogStates.waiting_for_phone)
async def process_phone(message: Message, state: FSMContext):
    """
    Обрабатывает введенный телефон.
    
    Args:
        message: Сообщение от пользователя
        state: Состояние FSM
    """
    phone = message.text.strip()
    
    # Простая валидация телефона
    if not (phone.startswith('+7') or phone.startswith('8')) or len(phone) < 11:
        await message.answer(
            "❌ Неверный формат телефона. Попробуйте еще раз:"
        )
        return
    
    await state.update_data(phone=phone)
    await state.set_state(DialogStates.waiting_for_animal_type)
    
    text = """
🐾 Выберите тип вашего животного:
    """
    
    await message.answer(
        text,
        reply_markup=get_animal_type_keyboard()
    )


@router.callback_query(F.data.startswith("animal_"))
async def process_animal_type(callback: CallbackQuery, state: FSMContext):
    """
    Обрабатывает выбранный тип животного.
    
    Args:
        callback: Callback запрос
        state: Состояние FSM
    """
    animal_type_map = {
        "animal_dog": "Собака",
        "animal_cat": "Кошка",
        "animal_rabbit": "Кролик",
        "animal_hamster": "Хомяк",
        "animal_bird": "Птица",
        "animal_reptile": "Рептилия"
    }
    
    animal_type = animal_type_map.get(callback.data)
    if not animal_type:
        await callback.answer("Неверный тип животного")
        return
    
    await state.update_data(animal_type=animal_type)
    await state.set_state(DialogStates.waiting_for_symptoms)
    
    text = """
📝 Опишите симптомы вашего питомца:

Пожалуйста, укажите:
• Когда появились симптомы
• Как изменилось поведение
• Что именно беспокоит
• Есть ли другие признаки

Чем подробнее описание, тем точнее будет анализ.
    """
    
    await callback.message.edit_text(
        text,
        reply_markup=get_back_to_main_keyboard()
    )
    await callback.answer()


@router.message(DialogStates.waiting_for_symptoms)
async def process_symptoms(message: Message, state: FSMContext, api_client: APIClient):
    """
    Обрабатывает описание симптомов и отправляет на анализ через RAG.
    
    Args:
        message: Сообщение от пользователя
        state: Состояние FSM
    """
    await state.update_data(symptoms=message.text)
    data = await state.get_data()
    
    # Показываем, что идет анализ
    processing_msg = await message.answer("🔍 Анализирую симптомы... Пожалуйста, подождите.")
    
    try:
        # Формируем запрос для RAG поиска
        animal_type = data["animal_type"].lower()
        symptoms = data["symptoms"]
        
        # Маппинг типов животных
        animal_map = {
            "собака": "dog",
            "кошка": "cat", 
            "птица": "bird",
            "кролик": "cat",  # Используем cat как ближайший
            "хомяк": "cat",
            "рептилия": "bird"  # Используем bird как ближайший
        }
        
        species = animal_map.get(animal_type, "cat")
        
        # Поиск через RAG API
        search_data = {
            "symptoms": [symptoms],
            "species": species,
            "k": 3
        }
        
        result = await api_client.search_by_symptoms_rag(search_data)
        
        if result and result.get('chunks'):
            chunks = result['chunks']
            
            # Формируем ответ на основе найденных чанков
            analysis_parts = []
            
            for i, chunk in enumerate(chunks[:2], 1):  # Берем первые 2 результата
                disease = chunk.get('disease', 'Неизвестная болезнь')
                species_name = chunk.get('species', 'unknown')
                description = chunk.get('description', '')
                symptoms_list = chunk.get('symptoms', [])
                treatment = chunk.get('treatment', '')
                
                analysis_parts.append(f"""
🔸 **{disease}** ({species_name})
📝 {description[:200]}{'...' if len(description) > 200 else ''}
""")
                
                if symptoms_list:
                    symptoms_text = ', '.join(symptoms_list[:3])  # Первые 3 симптома
                    analysis_parts.append(f"⚠️ Симптомы: {symptoms_text}")
                
                if treatment:
                    treatment_text = treatment[:150] + '...' if len(treatment) > 150 else treatment
                    analysis_parts.append(f"💊 Лечение: {treatment_text}")
                
                analysis_parts.append("")
            
            analysis_text = f"""
🔍 Результат анализа симптомов

👤 Владелец: {data['name']}
📞 Телефон: {data['phone']}
🐾 Животное: {data['animal_type']}

📋 Найденная информация:
{''.join(analysis_parts)}

⚠️ **Важно**: Это справочная информация из базы знаний. 
При серьезных симптомах обязательно обратитесь к ветеринару!
            """
            
            await processing_msg.edit_text(
                analysis_text,
                reply_markup=get_back_to_main_keyboard(),
                parse_mode="Markdown"
            )
        else:
            await processing_msg.edit_text(
                "❌ В базе знаний не найдена информация по вашим симптомам. Обратитесь к ветеринару.",
                reply_markup=get_back_to_main_keyboard()
            )
    
    except Exception as e:
        logger.error(f"Ошибка при анализе симптомов: {e}")
        await processing_msg.edit_text(
            "❌ Произошла ошибка при анализе. Попробуйте позже.",
            reply_markup=get_back_to_main_keyboard()
        )
    
    # Сбрасываем состояние
    await state.clear()
