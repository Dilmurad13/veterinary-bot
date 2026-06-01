"""
Роутер для обработки диалогов с анализом симптомов через OpenAI.
"""

import os
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from openai import AsyncOpenAI
from dotenv import load_dotenv

from database.connection import get_db
from models.client import Client, DialogRequest, DialogResponse, ClientCreate
from services.openai_service import OpenAIService

load_dotenv()

router = APIRouter()

# Инициализация OpenAI клиента
def get_openai_service():
    """Получение OpenAI сервиса."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY не найден")
    
    openai_client = AsyncOpenAI(api_key=api_key)
    from services.rag_service import RAGService
    rag_service = RAGService()
    return OpenAIService(openai_client, rag_service)


@router.post("/dialog", response_model=DialogResponse)
async def analyze_symptoms(
    request: DialogRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Анализ симптомов животного с помощью OpenAI.
    
    Args:
        request: Данные о клиенте и симптомах
        db: Сессия базы данных
        
    Returns:
        DialogResponse: Результат анализа с рекомендациями
    """
    try:
        # Получение OpenAI сервиса
        openai_service = get_openai_service()
        
        # Получение базы знаний
        knowledge_base = await openai_service.get_knowledge_base()
        
        # Создание промпта для анализа
        prompt = f"""
        Вы - опытный ветеринар. Проанализируйте симптомы животного на основе предоставленной базы знаний.
        
        База знаний:
        {knowledge_base}
        
        Данные о животном:
        - Вид: {request.animal_type}
        - Кличка: {request.animal_name or 'Не указано'}
        - Симптомы: {request.symptoms}
        
        Предоставьте:
        1. Предварительный анализ симптомов
        2. Возможные причины
        3. Рекомендации по первой помощи
        4. Срочность обращения к ветеринару (низкая/средняя/высокая)
        5. Дополнительные вопросы для уточнения
        
        Ответ должен быть структурированным и понятным для владельца животного.
        """
        
        # Анализ через OpenAI
        ai_analysis = await openai_service.analyze_symptoms(prompt)
        
        # Сохранение клиента в базу данных
        client_data = ClientCreate(
            name=request.name,
            phone=request.phone,
            animal_type=request.animal_type,
            animal_name=request.animal_name,
            symptoms=request.symptoms
        )
        
        client = Client(
            name=client_data.name,
            phone=client_data.phone,
            animal_type=client_data.animal_type,
            animal_name=client_data.animal_name,
            symptoms=client_data.symptoms,
            ai_analysis=ai_analysis,
            is_processed=True
        )
        
        db.add(client)
        await db.commit()
        await db.refresh(client)
        
        return DialogResponse(
            client_id=client.id,
            ai_analysis=ai_analysis,
            message="Анализ симптомов завершен. Рекомендуем записаться на прием к ветеринару."
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при анализе симптомов: {str(e)}")