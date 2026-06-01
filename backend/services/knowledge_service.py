"""
Сервис для работы с базой знаний.
"""
import os
from pathlib import Path
from typing import Optional


class KnowledgeService:
    """Сервис для работы с базой знаний о симптомах."""
    
    def __init__(self):
        """Инициализация сервиса."""
        self.knowledge_file = Path("knowledge_base/symptoms.md")
    
    async def get_knowledge_base(self) -> str:
        """
        Получает содержимое базы знаний.
        
        Returns:
            Содержимое файла с базой знаний
        """
        try:
            if self.knowledge_file.exists():
                with open(self.knowledge_file, "r", encoding="utf-8") as file:
                    return file.read()
            else:
                return self._get_default_knowledge_base()
        except Exception as e:
            return f"Ошибка при чтении базы знаний: {str(e)}"
    
    def _get_default_knowledge_base(self) -> str:
        """
        Возвращает базовую базу знаний по умолчанию.
        
        Returns:
            Базовая база знаний
        """
        return """
        # База знаний о симптомах животных
        
        ## Общие симптомы, требующие внимания:
        
        ### Собаки:
        - Вялость и апатия
        - Отказ от еды более 24 часов
        - Рвота или диарея
        - Затрудненное дыхание
        - Хромота
        - Изменение поведения
        
        ### Кошки:
        - Снижение активности
        - Отказ от еды
        - Частое мочеиспускание или его отсутствие
        - Агрессивное поведение
        - Скрытность
        - Изменение аппетита
        
        ### Птицы:
        - Вялость
        - Отказ от еды
        - Изменение голоса
        - Проблемы с дыханием
        - Изменение помета
        
        ## Срочные симптомы (требуют немедленного обращения):
        - Кровотечение
        - Потеря сознания
        - Затрудненное дыхание
        - Сильная боль
        - Травмы
        - Отравление
        """
