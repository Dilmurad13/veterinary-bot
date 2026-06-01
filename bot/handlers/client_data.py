"""
Обработчик для работы с данными клиентов.
"""

from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from services.api_client import APIClient

router = Router()


@router.callback_query(F.data == "my_data")
async def show_client_data(callback: CallbackQuery):
    """
    Показать данные клиента.
    
    Args:
        callback: Callback запрос
    """
    try:
        api_client = APIClient()
        clients_data = await api_client.get_client_data()
        
        if not clients_data:
            await callback.message.edit_text(
                "📊 У вас пока нет записей в системе.\n\n"
                "Создайте первую запись через анализ симптомов или запись на прием.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")]
                ])
            )
            await callback.answer()
            return
        
        # Показываем последние 5 записей
        recent_clients = clients_data[-5:]
        
        data_text = "📊 **Ваши данные в системе:**\n\n"
        
        for i, client in enumerate(recent_clients, 1):
            data_text += f"**{i}. {client['name']}**\n"
            data_text += f"📞 Телефон: {client['phone']}\n"
            data_text += f"🐾 Животное: {client['animal_type']}"
            if client['animal_name']:
                data_text += f" ({client['animal_name']})"
            data_text += f"\n📅 Дата: {client['created_at'][:10]}\n"
            data_text += f"✅ Обработан: {'Да' if client['is_processed'] else 'Нет'}\n\n"
        
        if len(clients_data) > 5:
            data_text += f"... и еще {len(clients_data) - 5} записей\n\n"
        
        data_text += "💡 Для получения полного отчета обратитесь к администратору."
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="🔍 Новый анализ", callback_data="analyze_symptoms"),
                InlineKeyboardButton(text="📅 Запись на прием", callback_data="make_appointment")
            ],
            [InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")]
        ])
        
        await callback.message.edit_text(
            data_text,
            reply_markup=keyboard,
            parse_mode="Markdown"
        )
        await callback.answer()
        
    except Exception as e:
        error_text = f"""
❌ **Ошибка при получении данных**

Не удалось загрузить ваши данные.

**Ошибка:** {str(e)}

Попробуйте позже или обратитесь к администратору.
        """
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Главное меню", callback_data="main_menu")]
        ])
        
        await callback.message.edit_text(
            error_text,
            reply_markup=keyboard,
            parse_mode="Markdown"
        )
        await callback.answer()
