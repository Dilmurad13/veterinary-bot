"""
Клиент для работы с API бэкенда.
"""

import httpx
from typing import Dict, List, Optional, Any
from datetime import date, time

from config.settings import settings


class APIClient:
    """Клиент для работы с API бэкенда."""
    
    def __init__(self):
        """Инициализация клиента."""
        self.base_url = settings.API_BASE_URL
        self.timeout = 30.0
    
    async def analyze_symptoms(
        self,
        name: str,
        phone: str,
        animal_type: str,
        animal_name: Optional[str],
        symptoms: str
    ) -> Dict[str, Any]:
        """
        Анализ симптомов через API.
        
        Args:
            name: Имя владельца
            phone: Номер телефона
            animal_type: Вид животного
            animal_name: Кличка животного
            symptoms: Описание симптомов
            
        Returns:
            Dict: Результат анализа
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/dialog",
                json={
                    "name": name,
                    "phone": phone,
                    "animal_type": animal_type,
                    "animal_name": animal_name,
                    "symptoms": symptoms
                }
            )
            response.raise_for_status()
            return response.json()
    
    async def get_available_appointments(self) -> List[Dict[str, Any]]:
        """
        Получение доступных дат для записи.
        
        Returns:
            List[Dict]: Список доступных дат и времени
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.base_url}/api/appointments")
            response.raise_for_status()
            return response.json()
    
    async def create_appointment(
        self,
        client_id: int,
        appointment_date: str,
        appointment_time: str,
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Создание записи на прием.
        
        Args:
            client_id: ID клиента
            appointment_date: Дата приема
            appointment_time: Время приема
            notes: Дополнительные заметки
            
        Returns:
            Dict: Созданная запись
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/appointment/create",
                json={
                    "client_id": client_id,
                    "appointment_date": appointment_date,
                    "appointment_time": appointment_time,
                    "notes": notes
                }
            )
            response.raise_for_status()
            return response.json()
    
    async def get_client_data(self) -> List[Dict[str, Any]]:
        """
        Получение данных клиентов.
        
        Returns:
            List[Dict]: Список клиентов
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.base_url}/api/client-data/list")
            response.raise_for_status()
            return response.json()
    
    async def search_by_symptoms_rag(self, search_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Поиск по симптомам через RAG API.
        
        Args:
            search_data: Данные для поиска (symptoms, species, k)
            
        Returns:
            Dict: Результат поиска
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/rag/search-by-symptoms",
                json=search_data
            )
            response.raise_for_status()
            return response.json()
    
    async def search_rag(self, query: str, k: int = 3) -> Dict[str, Any]:
        """
        Поиск через RAG API.
        
        Args:
            query: Поисковый запрос
            k: Количество результатов
            
        Returns:
            Dict: Результат поиска
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/rag/search",
                json={"query": query, "k": k}
            )
            response.raise_for_status()
            return response.json()
    
    async def get_rag_stats(self) -> Dict[str, Any]:
        """
        Получение статистики RAG системы.
        
        Returns:
            Dict: Статистика базы знаний
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.base_url}/api/rag/stats")
            response.raise_for_status()
            return response.json()
    
    async def health_check(self) -> bool:
        """
        Проверка доступности API.
        
        Returns:
            bool: True если API доступен
        """
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/health")
                return response.status_code == 200
        except Exception:
            return False