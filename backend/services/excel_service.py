"""
Сервис для экспорта данных в Excel.
"""
import pandas as pd
import tempfile
import os
from typing import List
from datetime import datetime


class ExcelService:
    """Сервис для работы с Excel файлами."""
    
    async def export_clients_to_excel(self, clients: List) -> str:
        """
        Экспортирует данные клиентов в Excel файл.
        
        Args:
            clients: Список клиентов для экспорта
            
        Returns:
            Путь к созданному Excel файлу
        """
        try:
            # Подготавливаем данные для экспорта
            data = []
            for client in clients:
                data.append({
                    "ID": client.id,
                    "Имя": client.name,
                    "Телефон": client.phone,
                    "Тип животного": client.animal_type,
                    "Кличка животного": client.animal_name or "Не указано",
                    "Симптомы": client.symptoms,
                    "Анализ ИИ": client.ai_analysis or "Не проведен",
                    "Дата создания": client.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                    "Дата обновления": client.updated_at.strftime("%Y-%m-%d %H:%M:%S") if client.updated_at else "Не обновлялся",
                    "Обработан": "Да" if client.is_processed else "Нет"
                })
            
            # Создаем DataFrame
            df = pd.DataFrame(data)
            
            # Создаем временный файл
            with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_file:
                file_path = tmp_file.name
            
            # Записываем в Excel с форматированием
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Клиенты', index=False)
                
                # Получаем лист для форматирования
                worksheet = writer.sheets['Клиенты']
                
                # Автоподбор ширины колонок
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
            
            return file_path
            
        except Exception as e:
            raise Exception(f"Ошибка при создании Excel файла: {str(e)}")
