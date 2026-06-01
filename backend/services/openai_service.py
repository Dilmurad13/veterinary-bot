"""
Сервис для работы с OpenAI API.
"""

import os
from pathlib import Path
from openai import AsyncOpenAI
from typing import Optional, List, Dict
from .rag_service import RAGService


class OpenAIService:
    """Сервис для работы с OpenAI API."""
    
    def __init__(self, client: AsyncOpenAI, rag_service: Optional[RAGService] = None):
        """
        Инициализация сервиса.
        
        Args:
            client: Асинхронный клиент OpenAI
            rag_service: RAG сервис для поиска релевантных чанков
        """
        self.client = client
        self.model = "gpt-4o-mini"
        self.rag_service = rag_service or RAGService()
    
    async def get_knowledge_base(self) -> str:
        """
        Получение базы знаний из файла symptoms.md.
        
        Returns:
            str: Содержимое базы знаний
        """
        try:
            # Путь к файлу базы знаний
            knowledge_path = Path(__file__).parent.parent / "knowledge_base" / "symptoms.md"
            
            with open(knowledge_path, "r", encoding="utf-8") as file:
                return file.read()
        except FileNotFoundError:
            return "База знаний не найдена."
        except Exception as e:
            return f"Ошибка при чтении базы знаний: {str(e)}"
    
    async def analyze_symptoms(self, prompt: str) -> str:
        """
        Анализ симптомов с помощью OpenAI.
        
        Args:
            prompt: Промпт для анализа
            
        Returns:
            str: Результат анализа от OpenAI
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Вы - опытный ветеринар с многолетним стажем. Анализируйте симптомы животных профессионально и давайте краткие и четкие рекомендации."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=1500,
                temperature=0.2
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Ошибка при обращении к OpenAI: {str(e)}"
    
    async def analyze_with_rag(self, query: str, k: int = 3) -> Dict:
        """
        Анализ с использованием RAG системы.
        
        Args:
            query: Поисковый запрос
            k: Количество релевантных чанков
            
        Returns:
            Dict с ответом и использованными чанками
        """
        try:
            # Поиск релевантных чанков
            relevant_chunks = await self.rag_service.get_relevant_chunks(query, k)
            
            if not relevant_chunks:
                return {
                    "answer": "В базе знаний не найдена информация по вашему запросу.",
                    "chunks": [],
                    "sources": []
                }
            
            # Формирование контекста
            context = "\n\n".join([
                f"[ID {chunk['id']}]\n{chunk['body']}" 
                for chunk in relevant_chunks
            ])
            
            # Системный промпт для RAG
            system_prompt = """
Ты — ветеринарный ассистент-ретривер. Отвечай ТОЛЬКО на основе переданных фрагментов базы.
Правила:
- Сначала укажи вид животного (если явно указан в вопросе — используй его, иначе — из контекста).
- Дай краткий ответ по сути (описание, ключевые симптомы, подходы к лечению), ссылаясь на источники [ID ...].
- Если в данных присутствуют потенциально токсичные или устаревшие препараты/подходы, явно вынеси предупреждение.
- Если информации недостаточно, скажи, что в базе нет нужных сведений (не фантазируй и не давай клинических рекомендаций вне базы).
- НЕ ставь диагнозы и НЕ заменяй очную консультацию ветеринара.
Формат:
1) Короткий ответ (3–6 предложений)
2) Предупреждения (если есть)
3) Источники: перечисли ID использованных чанков
""".strip()
            
            # Формирование пользовательского сообщения
            user_message = f"""
Вопрос:
{query}

Контекстные фрагменты базы (используй только их):
{context}
"""
            
            # Запрос к OpenAI
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=2000,
                temperature=0.2
            )
            
            answer = response.choices[0].message.content
            sources = [chunk["id"] for chunk in relevant_chunks]
            
            return {
                "answer": answer,
                "chunks": relevant_chunks,
                "sources": sources
            }
            
        except Exception as e:
            return {
                "answer": f"Ошибка при обработке запроса: {str(e)}",
                "chunks": [],
                "sources": []
            }
    
    async def get_disease_info(self, disease_name: str, species: Optional[str] = None) -> Dict:
        """
        Получение информации о конкретной болезни.
        
        Args:
            disease_name: Название болезни
            species: Вид животного (опционально)
            
        Returns:
            Dict с информацией о болезни
        """
        query = f"{disease_name}"
        if species:
            query = f"{species} {disease_name}"
        
        return await self.analyze_with_rag(query, k=3)
    
    async def search_by_symptoms(self, symptoms: List[str], species: Optional[str] = None) -> Dict:
        """
        Поиск болезней по симптомам.
        
        Args:
            symptoms: Список симптомов
            species: Вид животного (опционально)
            
        Returns:
            Dict с найденными болезнями
        """
        symptoms_text = ", ".join(symptoms)
        query = f"симптомы {symptoms_text}"
        if species:
            query = f"{species} {query}"
        
        return await self.analyze_with_rag(query, k=3)