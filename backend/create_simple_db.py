"""
Минимальная версия создания векторной базы без загрузки моделей.
"""
import json
import numpy as np
from pathlib import Path
import re
import unicodedata


def normalize_text(text):
    """Нормализация текста."""
    text = text.replace("\ufeff", "")
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text


def slugify(text):
    """Создание slug из текста."""
    text = unicodedata.normalize("NFKD", text)
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).strip().lower()
    text = re.sub(r"[\s_-]+", "_", text)
    return text


def find_section(label_regex, text):
    """Поиск секции в тексте."""
    pattern = rf'(?is){label_regex}\s*(.*?)(?=\n\s*(_?\*?\*?\s*(?:Описание|Симптомы|Лечение)\s*:?\s*\*?\*?_?)\s*|^\s*###\s+|^\s*##\s+|^\s*#\s+|$\Z)'
    match = re.search(pattern, text, flags=re.IGNORECASE|re.DOTALL|re.MULTILINE)
    return match.group(1).strip() if match else ""


def create_simple_vector_db():
    """Создание простой векторной базы без ML моделей."""
    print("🚀 Создание простой векторной базы данных...")
    
    # Проверка файла
    if not Path("PROMT.md").exists():
        print("❌ Файл PROMT.md не найден")
        return False
    
    try:
        # Чтение файла
        with open("PROMT.md", "r", encoding="utf-8") as file:
            raw_text = file.read()
        
        # Нормализация
        norm_text = normalize_text(raw_text)
        
        # Маппинг видов
        species_map = {"кошки": "cat", "собаки": "dog", "лошади": "horse", "птицы": "bird"}
        
        # Парсинг
        species_blocks = re.split(r'(?m)^(?=\s*#\s+)', norm_text.strip())
        chunks = []
        
        for block in species_blocks:
            species_match = re.search(r'(?m)^\s*#\s+([^\n#]+?)\s*$', block)
            if not species_match:
                continue
                
            species_ru = species_match.group(1).strip().lower()
            species_code = species_map.get(species_ru, slugify(species_ru))
            
            # Поиск блока "## Болезни"
            diseases_match = re.search(
                r'(?ims)^\s*##\s*Болезни\s*(.*?)(?=^\s*##\s+\S|^\s*#\s+\S|$\Z)', 
                block
            )
            if not diseases_match:
                continue
                
            diseases_block = diseases_match.group(1).strip()
            disease_blocks = re.split(r'(?m)^(?=\s*###\s+)', diseases_block)
            
            for disease_block in disease_blocks:
                title_match = re.search(r'(?m)^\s*###\s+([^\n#]+?)\s*$', disease_block)
                if not title_match:
                    continue
                    
                title = title_match.group(1).strip()
                
                # Извлечение секций
                description = find_section(r'_?\*?\*?\s*Описание\s*:?\s*\*?\*?_?', disease_block)
                symptoms_raw = find_section(r'_?\*?\*?\s*Симптомы\s*:?\s*\*?\*?_?', disease_block)
                treatment = find_section(r'_?\*?\*?\s*Лечение\s*:?\s*\*?\*?_?', disease_block)
                
                # Обработка симптомов
                symptoms = []
                for line in symptoms_raw.splitlines():
                    line = line.strip()
                    if not line:
                        continue
                    line = re.sub(r'^[\*\-\u2013\u2014]\s*', "", line)
                    if line:
                        symptoms.append(line)
                
                # Создание чанка
                chunk = {
                    "id": f"{species_code}_{slugify(title)[:60]}",
                    "species": species_code,
                    "disease": title,
                    "description": description,
                    "symptoms": symptoms,
                    "treatment": treatment,
                    "body": disease_block.strip()
                }
                chunks.append(chunk)
        
        print(f"📚 Загружено {len(chunks)} чанков из базы знаний")
        
        # Создание простых эмбеддингов (TF-IDF)
        from sklearn.feature_extraction.text import TfidfVectorizer
        
        # Подготовка текстов
        texts = []
        for chunk in chunks:
            species = chunk.get("species", "")
            disease = chunk.get("disease", "").strip()
            desc = (chunk.get("description", "") or "").strip()
            symp_list = chunk.get("symptoms", []) or []
            treat = (chunk.get("treatment", "") or "").strip()
            
            text = f"{species} {disease} {desc} {' '.join(symp_list)} {treat}".lower()
            texts.append(text)
        
        # Создание TF-IDF векторов
        vectorizer = TfidfVectorizer(max_features=1000, stop_words=None)
        tfidf_matrix = vectorizer.fit_transform(texts)
        
        # Создание простого индекса
        import faiss
        index = faiss.IndexFlatIP(tfidf_matrix.shape[1])
        index.add(tfidf_matrix.toarray().astype('float32'))
        
        # Метаданные
        metadata = []
        for chunk in chunks:
            metadata.append({
                "id": chunk["id"],
                "species": chunk.get("species", ""),
                "disease": chunk.get("disease", ""),
                "has_description": bool(chunk.get("description")),
                "has_symptoms": bool(chunk.get("symptoms")),
                "has_treatment": bool(chunk.get("treatment")),
                "keywords": []
            })
        
        # Создание директории
        storage_dir = Path("vector_storage")
        storage_dir.mkdir(exist_ok=True)
        
        # Сохранение
        faiss.write_index(index, str(storage_dir / "faiss_index.bin"))
        np.save(storage_dir / "embeddings.npy", tfidf_matrix.toarray())
        
        with open(storage_dir / "metadata.json", 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        with open(storage_dir / "chunks.json", 'w', encoding='utf-8') as f:
            json.dump(chunks, f, ensure_ascii=False, indent=2)
        
        model_info = {
            "model_name": "tfidf",
            "embedding_dim": tfidf_matrix.shape[1],
            "num_embeddings": tfidf_matrix.shape[0],
            "created_at": str(Path().cwd())
        }
        with open(storage_dir / "model_info.json", 'w', encoding='utf-8') as f:
            json.dump(model_info, f, ensure_ascii=False, indent=2)
        
        print("✅ Простая векторная база создана успешно!")
        print(f"   📊 Статистика:")
        print(f"      - Модель: TF-IDF")
        print(f"      - Размерность: {tfidf_matrix.shape[1]}")
        print(f"      - Эмбеддингов: {tfidf_matrix.shape[0]}")
        print(f"      - Чанков: {len(chunks)}")
        
        # Тестовый поиск
        print("\n🔍 Тестовый поиск...")
        test_queries = ["кошка кашляет", "собака не ест"]
        
        for query in test_queries:
            query_vector = vectorizer.transform([query.lower()])
            distances, indices = index.search(query_vector.toarray().astype('float32'), k=2)
            
            print(f"   '{query}' -> {len(indices[0])} результатов")
            for i, idx in enumerate(indices[0]):
                if idx < len(chunks):
                    chunk = chunks[idx]
                    print(f"      {i+1}. {chunk['disease']} ({chunk['species']})")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("🏥 Создание простой векторной базы (TF-IDF)")
    print("=" * 60)
    
    success = create_simple_vector_db()
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 Простая векторная база готова!")
        print("   Теперь можно запускать API сервер:")
        print("   venv\\Scripts\\python.exe -m uvicorn main:app --reload")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ Не удалось создать векторную базу")
        print("=" * 60)
