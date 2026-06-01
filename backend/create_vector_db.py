"""
Скрипт для создания векторной базы данных.
Запускается один раз для создания и сохранения векторной базы.
"""
import asyncio
import os
from pathlib import Path
from services.rag_service import RAGService


async def create_vector_database():
    """Создание и сохранение векторной базы данных."""
    print("🚀 Создание векторной базы данных...")
    
    # Проверка наличия файла базы знаний
    knowledge_file = "PROMT.md"
    if not Path(knowledge_file).exists():
        print(f"❌ Файл базы знаний не найден: {knowledge_file}")
        print("   Убедитесь, что файл PROMT.md находится в текущей директории")
        return False
    
    try:
        # Создание RAG сервиса с векторным хранилищем
        rag_service = RAGService(knowledge_file, use_vector_storage=True)
        
        # Загрузка базы знаний
        print("📚 Загрузка базы знаний...")
        await rag_service.load_knowledge_base()
        
        # Создание векторной базы
        print("🔍 Создание эмбеддингов и индекса...")
        await rag_service.initialize_embeddings()
        
        # Проверка результата
        if rag_service.vector_storage.is_database_ready():
            info = rag_service.get_database_info()
            print("\n✅ Векторная база данных успешно создана!")
            print(f"   📊 Статистика:")
            print(f"      - Модель: {info.get('model_name', 'N/A')}")
            print(f"      - Размерность: {info.get('embedding_dim', 'N/A')}")
            print(f"      - Эмбеддингов: {info.get('num_embeddings', 'N/A')}")
            print(f"      - Чанков: {info.get('num_chunks', 'N/A')}")
            print(f"      - Виды животных: {list(info.get('species_distribution', {}).keys())}")
            print(f"   📁 Файлы сохранены в: {info.get('storage_dir', 'N/A')}")
            
            # Тестовый поиск
            print("\n🔍 Тестовый поиск...")
            test_queries = [
                "кошка кашляет",
                "собака не ест",
                "лошадь хромает",
                "птица не летает"
            ]
            
            for query in test_queries:
                chunks = await rag_service.get_relevant_chunks(query, k=2)
                print(f"   '{query}' -> {len(chunks)} результатов")
                if chunks:
                    print(f"      Первый: {chunks[0]['disease']} ({chunks[0]['species']})")
            
            print("\n🎉 Векторная база готова к использованию!")
            return True
        else:
            print("❌ Ошибка создания векторной базы")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка при создании векторной базы: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


async def test_existing_database():
    """Тестирование существующей векторной базы."""
    print("🔍 Тестирование существующей векторной базы...")
    
    try:
        rag_service = RAGService("PROMT.md", use_vector_storage=True)
        
        # Попытка загрузки существующей базы
        if rag_service.vector_storage.load_vector_database():
            print("✅ Существующая векторная база загружена")
            
            info = rag_service.get_database_info()
            print(f"   📊 Информация:")
            print(f"      - Модель: {info.get('model_name', 'N/A')}")
            print(f"      - Чанков: {info.get('num_chunks', 'N/A')}")
            print(f"      - Виды: {list(info.get('species_distribution', {}).keys())}")
            
            # Тестовый поиск
            test_query = "кошка тяжело дышит"
            chunks = await rag_service.get_relevant_chunks(test_query, k=3)
            print(f"\n🔍 Тест поиска '{test_query}':")
            for i, chunk in enumerate(chunks, 1):
                print(f"   {i}. {chunk['disease']} ({chunk['species']})")
                if 'similarity_score' in chunk:
                    print(f"      Схожесть: {chunk['similarity_score']:.3f}")
            
            return True
        else:
            print("❌ Векторная база не найдена или повреждена")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {str(e)}")
        return False


async def main():
    """Главная функция."""
    print("=" * 60)
    print("🏥 Создание векторной базы для ветеринарного бота")
    print("=" * 60)
    
    # Проверка существующей базы
    if await test_existing_database():
        print("\n❓ Векторная база уже существует. Пересоздать? (y/N): ", end="")
        response = input().strip().lower()
        if response not in ['y', 'yes', 'да']:
            print("✅ Используем существующую векторную базу")
            return
    
    # Создание новой базы
    success = await create_vector_database()
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 Векторная база данных готова!")
        print("   Теперь можно запускать API сервер:")
        print("   uvicorn main:app --reload")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ Не удалось создать векторную базу данных")
        print("   Проверьте ошибки выше и попробуйте снова")
        print("=" * 60)


if __name__ == "__main__":
    # Установка переменной окружения для тестирования
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  Для полного тестирования установите OPENAI_API_KEY")
        print("   export OPENAI_API_KEY='your-api-key'")
    
    # Запуск
    asyncio.run(main())
