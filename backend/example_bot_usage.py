"""
Пример использования RAG системы в Telegram боте.
"""
import asyncio
from services.rag_service import RAGService
from services.openai_service import OpenAIService
from openai import AsyncOpenAI
import os


class VeterinaryBotRAG:
    """Ветеринарный бот с RAG системой."""
    
    def __init__(self):
        """Инициализация бота."""
        self.rag_service = RAGService("PROMT.md")
        self.openai_service = None
        self.initialized = False
    
    async def initialize(self):
        """Инициализация RAG системы."""
        if self.initialized:
            return
        
        print("🤖 Инициализация ветеринарного бота...")
        
        # Загрузка базы знаний
        await self.rag_service.load_knowledge_base()
        print(f"📚 Загружено {len(self.rag_service.chunks)} чанков")
        
        # Инициализация эмбеддингов
        await self.rag_service.initialize_embeddings()
        print("🔍 Эмбеддинги созданы")
        
        # Инициализация OpenAI (если доступен)
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            client = AsyncOpenAI(api_key=api_key)
            self.openai_service = OpenAIService(client, self.rag_service)
            print("🤖 OpenAI сервис инициализирован")
        
        self.initialized = True
        print("✅ Бот готов к работе!")
    
    async def process_message(self, message: str, user_id: int = None) -> str:
        """
        Обработка сообщения пользователя.
        
        Args:
            message: Текст сообщения
            user_id: ID пользователя
            
        Returns:
            Ответ бота
        """
        if not self.initialized:
            await self.initialize()
        
        try:
            # Поиск релевантных чанков
            chunks = await self.rag_service.get_relevant_chunks(message, k=3)
            
            if not chunks:
                return "😔 В базе знаний не найдена информация по вашему запросу. Обратитесь к ветеринару."
            
            # Если есть OpenAI - используем RAG анализ
            if self.openai_service:
                result = await self.openai_service.analyze_with_rag(message, k=3)
                return result["answer"]
            
            # Простой ответ на основе найденных чанков
            response = "🔍 Найдена следующая информация:\n\n"
            
            for i, chunk in enumerate(chunks, 1):
                response += f"**{i}. {chunk['disease']}** ({chunk['species']})\n"
                
                if chunk.get('description'):
                    desc = chunk['description'][:200] + "..." if len(chunk['description']) > 200 else chunk['description']
                    response += f"📝 {desc}\n"
                
                if chunk.get('symptoms'):
                    symptoms = chunk['symptoms'][:3]  # Первые 3 симптома
                    response += f"⚠️ Симптомы: {', '.join(symptoms)}\n"
                
                response += f"🆔 ID: {chunk['id']}\n\n"
            
            response += "⚠️ **Важно**: Это справочная информация. Для точного диагноза обратитесь к ветеринару!"
            
            return response
            
        except Exception as e:
            return f"❌ Произошла ошибка: {str(e)}"
    
    async def get_disease_info(self, disease_name: str, species: str = None) -> str:
        """
        Получение информации о конкретной болезни.
        
        Args:
            disease_name: Название болезни
            species: Вид животного
            
        Returns:
            Информация о болезни
        """
        query = f"{species} {disease_name}" if species else disease_name
        return await self.process_message(query)
    
    async def search_by_symptoms(self, symptoms: list, species: str = None) -> str:
        """
        Поиск по симптомам.
        
        Args:
            symptoms: Список симптомов
            species: Вид животного
            
        Returns:
            Найденные болезни
        """
        symptoms_text = ", ".join(symptoms)
        query = f"симптомы {symptoms_text}"
        if species:
            query = f"{species} {query}"
        
        return await self.process_message(query)


async def demo_bot():
    """Демонстрация работы бота."""
    bot = VeterinaryBotRAG()
    
    # Инициализация
    await bot.initialize()
    
    # Тестовые сообщения
    test_messages = [
        "Кошка тяжело дышит и кашляет",
        "Собака не ест и вялая",
        "Лошадь хромает на переднюю ногу",
        "Птица не летает и сидит нахохлившись",
        "Астма у кошек",
        "Заворот желудка симптомы"
    ]
    
    print("\n🤖 Демонстрация ветеринарного бота с RAG:")
    print("=" * 50)
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n👤 Пользователь: {message}")
        response = await bot.process_message(message)
        print(f"🤖 Бот: {response[:300]}...")
        print("-" * 30)
    
    # Демонстрация специальных методов
    print("\n🔍 Поиск по симптомам:")
    symptoms = ["кашель", "одышка", "цианоз"]
    response = await bot.search_by_symptoms(symptoms, "cat")
    print(f"Симптомы {symptoms} у кошек: {response[:200]}...")


if __name__ == "__main__":
    # Установка переменной окружения для демо
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Для полной функциональности установите OPENAI_API_KEY")
        print("   export OPENAI_API_KEY='your-api-key'")
    
    # Запуск демо
    asyncio.run(demo_bot())
