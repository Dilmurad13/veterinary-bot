"""
Тестовый скрипт для проверки RAG системы.
"""
import asyncio
import os
from pathlib import Path
from services.rag_service import RAGService
from services.openai_service import OpenAIService
from openai import AsyncOpenAI


async def test_rag_system():
    """Тестирование RAG системы."""
    print("🚀 Запуск тестирования RAG системы...")
    
    # Инициализация сервисов
    rag_service = RAGService("PROMT.md")
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        print("❌ OPENAI_API_KEY не найден в переменных окружения")
        return
    
    client = AsyncOpenAI(api_key=api_key)
    openai_service = OpenAIService(client, rag_service)
    
    try:
        # Загрузка базы знаний
        print("📚 Загрузка базы знаний...")
        await rag_service.load_knowledge_base()
        print(f"✅ Загружено {len(rag_service.chunks)} чанков")
        
        # Инициализация эмбеддингов
        print("🔍 Инициализация эмбеддингов...")
        await rag_service.initialize_embeddings()
        print("✅ Эмбеддинги созданы")
        
        # Тестовые запросы
        test_queries = [
            "Кошка тяжело дышит и кашляет",
            "Заворот желудка у собаки",
            "Ньюкаслская болезнь у птиц",
            "Астма у кошек симптомы",
            "Лейкоз у лошадей лечение"
        ]
        
        print("\n🔍 Тестирование поиска...")
        for i, query in enumerate(test_queries, 1):
            print(f"\n--- Тест {i}: {query} ---")
            
            # Поиск релевантных чанков
            chunks = await rag_service.get_relevant_chunks(query, k=3)
            print(f"Найдено чанков: {len(chunks)}")
            
            for j, chunk in enumerate(chunks, 1):
                print(f"  {j}. {chunk['disease']} ({chunk['species']})")
                print(f"     ID: {chunk['id']}")
                if chunk.get('symptoms'):
                    symptoms = chunk['symptoms'][:3]  # Первые 3 симптома
                    print(f"     Симптомы: {', '.join(symptoms)}...")
            
            # RAG анализ
            if api_key:
                print(f"\n🤖 RAG анализ:")
                result = await openai_service.analyze_with_rag(query, k=3)
                print(f"Ответ: {result['answer'][:200]}...")
                print(f"Источники: {result['sources']}")
        
        print("\n✅ Тестирование завершено успешно!")
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {str(e)}")
        import traceback
        traceback.print_exc()


async def test_metadata_search():
    """Тестирование поиска по метаданным."""
    print("\n🔍 Тестирование поиска по метаданным...")
    
    rag_service = RAGService("PROMT.md")
    await rag_service.load_knowledge_base()
    await rag_service.initialize_embeddings()
    
    # Тест поиска по метаданным
    test_cases = [
        ("кошка", "cat"),
        ("собака", "dog"),
        ("лошадь", "horse"),
        ("птица", "bird")
    ]
    
    for species_ru, species_en in test_cases:
        print(f"\n--- Поиск для {species_ru} ---")
        chunks = await rag_service.get_relevant_chunks(species_ru, k=2)
        print(f"Найдено: {len(chunks)} чанков")
        
        for chunk in chunks:
            print(f"  - {chunk['disease']} ({chunk['species']})")


if __name__ == "__main__":
    # Установка переменной окружения для тестирования
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Установите OPENAI_API_KEY для полного тестирования")
        print("   export OPENAI_API_KEY='your-api-key'")
    
    # Запуск тестов
    asyncio.run(test_rag_system())
    asyncio.run(test_metadata_search())
