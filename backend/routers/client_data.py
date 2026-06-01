"""
Роутер для работы с данными клиентов и экспорта в Excel.
"""

import os
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import pandas as pd
from io import BytesIO

from database.connection import get_db
from models.client import Client, ClientResponse

router = APIRouter()


@router.get("/client-data")
async def export_client_data_to_excel(
    db: AsyncSession = Depends(get_db)
):
    """
    Экспорт всех данных о клиентах в Excel-файл.
    
    Args:
        db: Сессия базы данных
        
    Returns:
        FileResponse: Excel-файл с данными клиентов
    """
    try:
        # Получаем всех клиентов из базы данных
        result = await db.execute(select(Client))
        clients = result.scalars().all()
        
        if not clients:
            raise HTTPException(status_code=404, detail="Данные клиентов не найдены")
        
        # Подготавливаем данные для Excel
        client_data = []
        for client in clients:
            client_data.append({
                "ID": client.id,
                "Имя владельца": client.name,
                "Телефон": client.phone,
                "Вид животного": client.animal_type,
                "Кличка животного": client.animal_name or "Не указано",
                "Симптомы": client.symptoms,
                "Анализ ИИ": client.ai_analysis or "Не проведен",
                "Дата создания": client.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "Дата обновления": client.updated_at.strftime("%Y-%m-%d %H:%M:%S"),
                "Обработан": "Да" if client.is_processed else "Нет"
            })
        
        # Создаем DataFrame
        df = pd.DataFrame(client_data)
        
        # Создаем Excel файл в памяти
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Клиенты', index=False)
            
            # Настраиваем ширину колонок
            worksheet = writer.sheets['Клиенты']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        output.seek(0)
        
        # Генерируем имя файла с текущей датой
        filename = f"veterinary_clients_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        return FileResponse(
            path=output,
            filename=filename,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при экспорте данных: {str(e)}")


@router.get("/client-data/list", response_model=List[ClientResponse])
async def get_client_data_list(
    db: AsyncSession = Depends(get_db)
):
    """
    Получение списка всех клиентов.
    
    Args:
        db: Сессия базы данных
        
    Returns:
        List[ClientResponse]: Список клиентов
    """
    try:
        result = await db.execute(select(Client))
        clients = result.scalars().all()
        
        return [
            ClientResponse(
                id=client.id,
                name=client.name,
                phone=client.phone,
                animal_type=client.animal_type,
                animal_name=client.animal_name,
                symptoms=client.symptoms,
                ai_analysis=client.ai_analysis,
                created_at=client.created_at,
                updated_at=client.updated_at,
                is_processed=client.is_processed
            )
            for client in clients
        ]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при получении данных клиентов: {str(e)}")
