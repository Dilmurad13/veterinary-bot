"""
Упрощенный скрипт для создания векторной базы данных с легкой моделью.
"""
import asyncio
import os
from pathlib import Path
from services.rag_service import RAGService


async def create_vector_database_simple():
    """Создание векторной базы с упрощенной моделью."""
    print("🚀 Создание упрощенной векторной базы данных...")
    
    # Проверка наличия файла базы знаний
    knowledge_file = "PROMT.md"
    if not Path(knowledge_file).exists():
        print(f"❌ Файл базы знаний не найден: {knowledge_file}")
        return False
    
    try:
        # Создание RAG сервиса с упрощенной моделью
        rag_service = RAGService(knowledge_file, use_vector_storage=True)
        
        # Временно заменим модель на более легкую
        print("📚 Загрузка базы знаний...")
        await rag_service.load_knowledge_base()
        
        print("🔍 Создание эмбеддингов с упрощенной моделью...")
        
        # Используем более легкую модель для тестирования
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')  # Легкая модель ~90MB
        
        # Создаем эмбеддинги вручную
        chunks = rag_service.vector_storage.chunks
        embed_texts = []
        
        for chunk in chunks:
            species = chunk.get("species", "")
            disease = chunk.get("disease", "").strip()
            desc = (chunk.get("description", "") or "").strip()
            symp_list = chunk.get("symptoms", []) or []
            treat = (chunk.get("treatment", "") or "").strip()
            
            # Формирование текста для эмбеддинга
            text_to_embed = (
                f"[species:{species}] [disease:{disease}]\n"
                + (f"Описание: {desc}\n" if desc else "")
                + (f"Симптомы: " + "; ".join(symp_list) + "\n" if symp_list else "")
                + (f"Лечение: {treat}\n" if treat else "")
            ).strip()
            
            embed_texts.append(text_to_embed)
        
        print(f"📊 Создание эмбеддингов для {len(embed_texts)} текстов...")
        embeddings = model.encode(embed_texts, normalize_embeddings=True)
        
        # Создание FAISS индекса
        import faiss
        index = faiss.IndexFlatIP(embeddings.shape[1])
        index.add(embeddings)
        
        # Подготовка метаданных
        metadata = []
        for i, chunk in enumerate(chunks):
            metadata.append({
                "id": chunk["id"],
                "species": chunk.get("species", ""),
                "disease": chunk.get("disease", ""),
                "has_description": bool(chunk.get("description")),
                "has_symptoms": bool(chunk.get("symptoms")),
                "has_treatment": bool(chunk.get("treatment")),
                "keywords": []
            })
        
        # Сохранение векторной базы
        rag_service.vector_storage.save_vector_database(
            index=index,
            embeddings=embeddings,
            metadata=metadata,
            chunks=chunks,
            embed_ids=[chunk["id"] for chunk in chunks],
            model_name="all-MiniLM-L6-v2"
        )
        
        print("✅ Упрощенная векторная база создана успешно!")
        print(f"   📊 Статистика:")
        print(f"      - Модель: all-MiniLM-L6-v2")
        print(f"      - Размерность: {embeddings.shape[1]}")
        print(f"      - Эмбеддингов: {len(embeddings)}")
        print(f"      - Чанков: {len(chunks)}")
        
        # Тестовый поиск
        print("\n🔍 Тестовый поиск...")
        test_queries = ["кошка кашляет", "собака не ест"]
        
        for query in test_queries:
            chunks_result = rag_service.vector_storage.search_similar(query, k=2)
            print(f"   '{query}' -> {len(chunks_result)} результатов")
            if chunks_result:
                print(f"      Первый: {chunks_result[0]['disease']} ({chunks_result[0]['species']})")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при создании векторной базы: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("🏥 Создание упрощенной векторной базы")
    print("=" * 60)
    
    success = asyncio.run(create_vector_database_simple())
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 Упрощенная векторная база готова!")
        print("   Теперь можно запускать API сервер:")
        print("   venv\\Scripts\\python.exe -m uvicorn main:app --reload")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ Не удалось создать векторную базу")
        print("=" * 60)
