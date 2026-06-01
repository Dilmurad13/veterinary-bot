"""
RAG сервис для поиска релевантных чанков из базы знаний.
"""
import re
import json
import unicodedata
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import numpy as np
# from sentence_transformers import SentenceTransformer

# Временная заглушка для тестирования
class SentenceTransformer:
    def __init__(self, model_name):
        self.model_name = model_name
        print(f"Заглушка SentenceTransformer для модели: {model_name}")
    
    def encode(self, texts):
        # Возвращаем случайные эмбеддинги для тестирования
        import random
        return [[random.random() for _ in range(1024)] for _ in texts]
# import faiss

# Временная заглушка для faiss
class MockIndex:
    def __init__(self, dim):
        self.dim = dim
        print(f"Заглушка FAISS IndexFlatIP с размерностью: {dim}")
    
    def add(self, embeddings):
        print(f"Заглушка: добавлено {len(embeddings)} эмбеддингов")
    
    def search(self, query_embed, k):
        print(f"Заглушка: поиск {k} ближайших векторов")
        return [[0.5] * k], [[0] * k]
    
    def reconstruct(self, i):
        return [0.0] * self.dim

class faiss:
    IndexFlatIP = MockIndex
from .vector_storage import VectorStorage


class RAGService:
    """Сервис для RAG поиска с метатегами."""
    
    def __init__(self, knowledge_file_path: str = "PROMT.md", use_vector_storage: bool = True):
        """
        Инициализация RAG сервиса.
        
        Args:
            knowledge_file_path: Путь к файлу с базой знаний
            use_vector_storage: Использовать векторное хранилище
        """
        self.knowledge_file_path = Path(knowledge_file_path)
        self.use_vector_storage = use_vector_storage
        
        # Векторное хранилище
        if use_vector_storage:
            self.vector_storage = VectorStorage()
        else:
            self.vector_storage = None
            # Старый подход (в памяти)
            self.model = None
            self.index = None
            self.chunks = []
            self.embed_ids = []
            self.metadata = []
            self.id2chunk = {}
        
        # Маппинг видов животных
        self.species_map = {
            "кошки": "cat", 
            "собаки": "dog", 
            "лошади": "horse", 
            "птицы": "bird"
        }
    
    def _normalize_text(self, text: str) -> str:
        """Нормализация текста."""
        text = text.replace("\ufeff", "")
        text = unicodedata.normalize("NFKC", text)
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        return text
    
    def _slugify(self, text: str) -> str:
        """Создание slug из текста."""
        text = unicodedata.normalize("NFKD", text)
        text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).strip().lower()
        text = re.sub(r"[\s_-]+", "_", text)
        return text
    
    def _extract_upper_tokens(self, text: str) -> List[str]:
        """Извлечение аббревиатур из текста."""
        tokens = set(re.findall(r"\b[A-Z]{2,}\b", text or ""))
        return sorted(tokens)
    
    def _extract_latin_species(self, text: str) -> List[str]:
        """Извлечение латинских названий видов."""
        candidates = set(re.findall(r"\b([A-Z][a-z]+(?:\s+[a-z]+){0,2})\b", text or ""))
        bad_tokens = {"Opisanie", "Lechenie", "Simptomy"}
        return sorted([c for c in candidates if c not in bad_tokens])
    
    def _find_section(self, label_regex: str, text: str) -> str:
        """Поиск секции в тексте по регулярному выражению."""
        pattern = rf'(?is){label_regex}\s*(.*?)(?=\n\s*(_?\*?\*?\s*(?:Описание|Симптомы|Лечение)\s*:?\s*\*?\*?_?)\s*|^\s*###\s+|^\s*##\s+|^\s*#\s+|$\Z)'
        match = re.search(pattern, text, flags=re.IGNORECASE|re.DOTALL|re.MULTILINE)
        return match.group(1).strip() if match else ""
    
    async def load_knowledge_base(self) -> None:
        """Загрузка и парсинг базы знаний."""
        if self.use_vector_storage:
            # Попытка загрузить из векторного хранилища
            if self.vector_storage.load_vector_database():
                print("✅ Векторная база загружена из хранилища")
                return
            else:
                print("📚 Векторная база не найдена, создаем новую...")
        
        # Парсинг базы знаний
        try:
            with open(self.knowledge_file_path, "r", encoding="utf-8") as file:
                raw_text = file.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"Файл базы знаний не найден: {self.knowledge_file_path}")
        
        # Нормализация текста
        norm_text = self._normalize_text(raw_text)
        
        # Разделение на блоки по видам животных
        species_blocks = re.split(r'(?m)^(?=\s*#\s+)', norm_text.strip())
        chunks = []
        
        for block in species_blocks:
            species_match = re.search(r'(?m)^\s*#\s+([^\n#]+?)\s*$', block)
            if not species_match:
                continue
                
            species_ru = species_match.group(1).strip().lower()
            species_code = self.species_map.get(species_ru, self._slugify(species_ru))
            
            # Поиск блока "## Болезни"
            diseases_match = re.search(
                r'(?ims)^\s*##\s*Болезни\s*(.*?)(?=^\s*##\s+\S|^\s*#\s+\S|$\Z)', 
                block
            )
            if not diseases_match:
                continue
                
            diseases_block = diseases_match.group(1).strip()
            
            # Разделение на отдельные болезни
            disease_blocks = re.split(r'(?m)^(?=\s*###\s+)', diseases_block)
            
            for disease_block in disease_blocks:
                title_match = re.search(r'(?m)^\s*###\s+([^\n#]+?)\s*$', disease_block)
                if not title_match:
                    continue
                    
                title = title_match.group(1).strip()
                
                # Извлечение секций
                description = self._find_section(
                    r'_?\*?\*?\s*Описание\s*:?\s*\*?\*?_?', 
                    disease_block
                )
                symptoms_raw = self._find_section(
                    r'_?\*?\*?\s*Симптомы\s*:?\s*\*?\*?_?', 
                    disease_block
                )
                treatment = self._find_section(
                    r'_?\*?\*?\s*Лечение\s*:?\s*\*?\*?_?', 
                    disease_block
                )
                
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
                    "id": f"{species_code}_{self._slugify(title)[:60]}",
                    "species": species_code,
                    "disease": title,
                    "description": description,
                    "symptoms": symptoms,
                    "treatment": treatment,
                    "body": disease_block.strip()
                }
                chunks.append(chunk)
        
        if self.use_vector_storage:
            # Сохранение в векторное хранилище
            self.vector_storage.chunks = chunks
            print(f"📚 Загружено {len(chunks)} чанков из базы знаний")
        else:
            # Старый подход
            self.chunks = chunks
            self.id2chunk = {chunk["id"]: chunk for chunk in chunks}
            print(f"Загружено {len(chunks)} чанков из базы знаний")
    
    async def initialize_embeddings(self) -> None:
        """Инициализация эмбеддингов и индекса."""
        if self.use_vector_storage:
            # Загрузка модели для векторного хранилища
            if not self.vector_storage.load_model():
                # Создание новой модели
                model = SentenceTransformer("deepvk/USER-bge-m3")
                self.vector_storage.model = model
                self.vector_storage.model_name = "deepvk/USER-bge-m3"
            
            # Если база уже загружена, пропускаем создание
            if self.vector_storage.is_database_ready():
                print("✅ Векторная база уже готова")
                return
            
            # Создание новой векторной базы
            await self._create_vector_database()
        else:
            # Старый подход
            if not self.chunks:
                await self.load_knowledge_base()
            
            # Загрузка модели
            self.model = SentenceTransformer("deepvk/USER-bge-m3")
            
            # Подготовка текстов для эмбеддингов
            embed_texts = []
            embed_ids = []
            metadatas = []
            
            for chunk in self.chunks:
                species = chunk.get("species", "")
                disease = chunk.get("disease", "").strip()
                desc = (chunk.get("description", "") or "").strip()
                symp_list = chunk.get("symptoms", []) or []
                treat = (chunk.get("treatment", "") or "").strip()
                body = chunk.get("body", "") or ""
                
                # Извлечение ключевых слов
                uppers = self._extract_upper_tokens(body)
                latin = self._extract_latin_species(body)
                
                # Формирование текста для эмбеддинга
                text_to_embed = (
                    f"[species:{species}] [disease:{disease}]\n"
                    + (f"Описание: {desc}\n" if desc else "")
                    + (f"Симптомы: " + "; ".join(symp_list) + "\n" if symp_list else "")
                    + (f"Лечение: {treat}\n" if treat else "")
                    + (f"Ключевые: {'; '.join(uppers + latin)}" if (uppers or latin) else "")
                ).strip()
                
                embed_texts.append(text_to_embed)
                embed_ids.append(chunk["id"])
                metadatas.append({
                    "id": chunk["id"],
                    "species": species,
                    "disease": disease,
                    "has_description": bool(desc),
                    "has_symptoms": bool(symp_list),
                    "has_treatment": bool(treat),
                    "keywords": uppers + latin
                })
            
            # Создание эмбеддингов
            embeddings = self.model.encode(
                embed_texts,
                batch_size=32,
                show_progress_bar=True,
                normalize_embeddings=True
            )
            
            # Создание FAISS индекса
            self.index = faiss.IndexFlatIP(embeddings.shape[1])
            self.index.add(embeddings)
            
            self.embed_ids = embed_ids
            self.metadata = metadatas
            
            print(f"Создан индекс с {len(embed_texts)} эмбеддингами")
    
    async def _create_vector_database(self) -> None:
        """Создание векторной базы данных."""
        if not self.vector_storage.chunks:
            await self.load_knowledge_base()
        
        chunks = self.vector_storage.chunks
        model = self.vector_storage.model
        
        # Подготовка текстов для эмбеддингов
        embed_texts = []
        embed_ids = []
        metadatas = []
        
        for chunk in chunks:
            species = chunk.get("species", "")
            disease = chunk.get("disease", "").strip()
            desc = (chunk.get("description", "") or "").strip()
            symp_list = chunk.get("symptoms", []) or []
            treat = (chunk.get("treatment", "") or "").strip()
            body = chunk.get("body", "") or ""
            
            # Извлечение ключевых слов
            uppers = self._extract_upper_tokens(body)
            latin = self._extract_latin_species(body)
            
            # Формирование текста для эмбеддинга
            text_to_embed = (
                f"[species:{species}] [disease:{disease}]\n"
                + (f"Описание: {desc}\n" if desc else "")
                + (f"Симптомы: " + "; ".join(symp_list) + "\n" if symp_list else "")
                + (f"Лечение: {treat}\n" if treat else "")
                + (f"Ключевые: {'; '.join(uppers + latin)}" if (uppers or latin) else "")
            ).strip()
            
            embed_texts.append(text_to_embed)
            embed_ids.append(chunk["id"])
            metadatas.append({
                "id": chunk["id"],
                "species": species,
                "disease": disease,
                "has_description": bool(desc),
                "has_symptoms": bool(symp_list),
                "has_treatment": bool(treat),
                "keywords": uppers + latin
            })
        
        # Создание эмбеддингов
        embeddings = model.encode(
            embed_texts,
            batch_size=32,
            show_progress_bar=True,
            normalize_embeddings=True
        )
        
        # Создание FAISS индекса
        index = faiss.IndexFlatIP(embeddings.shape[1])
        index.add(embeddings)
        
        # Сохранение векторной базы
        self.vector_storage.save_vector_database(
            index=index,
            embeddings=embeddings,
            metadata=metadatas,
            chunks=chunks,
            embed_ids=embed_ids,
            model_name="deepvk/USER-bge-m3"
        )
        
        print(f"✅ Векторная база создана и сохранена с {len(embed_texts)} эмбеддингами")
    
    def _tokenize(self, text: str) -> List[str]:
        """Простая токенизация текста."""
        return re.findall(r"[a-zA-Zа-яА-Я0-9\-]+", (text or "").lower())
    
    def _meta_score(self, query: str, meta: Dict, chunk: Dict) -> float:
        """Вычисление мета-скор для чанка."""
        tokens = set(self._tokenize(query))
        score = 0.0
        
        # Приоритет по виду животного
        species = meta.get("species", "")
        if species and species in tokens:
            score += 3.0
        
        # Совпадения по названию болезни
        disease = (meta.get("disease") or "").lower()
        for token in tokens:
            if token and token in disease:
                score += 1.5
        
        # Ключевые слова из метаданных
        for keyword in meta.get("keywords", []):
            if keyword.lower() in query.lower():
                score += 1.0
        
        # Резерв: совпадения в теле
        body = (chunk.get("body") or "").lower()
        overlap = sum(1 for token in tokens if len(token) > 3 and token in body)
        score += 0.1 * min(overlap, 10)
        
        return score
    
    def _metadata_filter(self, query: str, top_k: int = 12) -> List[int]:
        """Фильтрация по метаданным."""
        scored = []
        for i, meta in enumerate(self.metadata):
            chunk = self.id2chunk[meta["id"]]
            score = self._meta_score(query, meta, chunk)
            if score > 0:
                scored.append((score, i))
        
        if not scored:
            scored = [(0.0, i) for i in range(len(self.metadata))]
        
        scored.sort(key=lambda x: x[0], reverse=True)
        return [i for _, i in scored[:top_k]]
    
    def _vector_rerank(self, query: str, candidates: List[int], k: int = 10) -> List[int]:
        """Переранжирование векторами."""
        if not self.model or not self.index:
            return candidates[:k]
        
        query_embed = self.model.encode([query], normalize_embeddings=True)
        
        if candidates:
            # Создание временного индекса для кандидатов
            candidate_embeddings = np.array([self.index.reconstruct(i) for i in candidates])
            temp_index = faiss.IndexFlatIP(candidate_embeddings.shape[1])
            temp_index.add(candidate_embeddings)
            
            distances, indices = temp_index.search(query_embed, min(k, len(candidates)))
            return [candidates[i] for i in indices[0]]
        else:
            # Fallback - глобальный поиск
            distances, indices = self.index.search(query_embed, k)
            return [int(i) for i in indices[0]]
    
    async def search(self, query: str, k: int = 3) -> List[Dict]:
        """
        Поиск релевантных чанков.
        
        Args:
            query: Поисковый запрос
            k: Количество возвращаемых чанков
            
        Returns:
            Список релевантных чанков с метаданными
        """
        if self.use_vector_storage:
            # Использование векторного хранилища
            if not self.vector_storage.is_database_ready():
                await self.initialize_embeddings()
            
            # Простой семантический поиск
            chunks = self.vector_storage.search_similar(query, k)
            
            # Преобразование в формат метаданных
            result = []
            for chunk in chunks:
                result.append({
                    "id": chunk["id"],
                    "species": chunk.get("species", ""),
                    "disease": chunk.get("disease", ""),
                    "has_description": bool(chunk.get("description")),
                    "has_symptoms": bool(chunk.get("symptoms")),
                    "has_treatment": bool(chunk.get("treatment")),
                    "keywords": chunk.get("keywords", []),
                    "similarity_score": chunk.get("similarity_score", 0.0)
                })
            
            return result
        else:
            # Старый подход
            if not self.index:
                await self.initialize_embeddings()
            
            # Фильтрация по метаданным
            candidates = self._metadata_filter(query, top_k=12)
            
            # Переранжирование векторами
            ranked_indices = self._vector_rerank(query, candidates, k=k)
            
            # Уникализация и ограничение результата
            seen = set()
            result = []
            for idx in ranked_indices:
                chunk_id = self.embed_ids[idx]
                if chunk_id not in seen:
                    result.append({
                        "id": chunk_id,
                        **self.metadata[idx]
                    })
                    seen.add(chunk_id)
                if len(result) >= k:
                    break
            
            return result
    
    async def get_chunk_by_id(self, chunk_id: str) -> Optional[Dict]:
        """Получение чанка по ID."""
        if self.use_vector_storage:
            return self.vector_storage.get_chunk_by_id(chunk_id)
        else:
            return self.id2chunk.get(chunk_id)
    
    async def get_relevant_chunks(self, query: str, k: int = 3) -> List[Dict]:
        """
        Получение релевантных чанков для запроса.
        
        Args:
            query: Поисковый запрос
            k: Количество чанков
            
        Returns:
            Список чанков с полной информацией
        """
        if self.use_vector_storage:
            # Прямой поиск в векторном хранилище
            if not self.vector_storage.is_database_ready():
                await self.initialize_embeddings()
            
            return self.vector_storage.search_similar(query, k)
        else:
            # Старый подход
            search_results = await self.search(query, k)
            chunks = []
            
            for result in search_results:
                chunk_id = result["id"]
                chunk = await self.get_chunk_by_id(chunk_id)
                if chunk:
                    chunks.append(chunk)
            
            return chunks
    
    def get_database_info(self) -> Dict:
        """
        Получение информации о базе данных.
        
        Returns:
            Словарь с информацией о базе
        """
        if self.use_vector_storage:
            return self.vector_storage.get_database_info()
        else:
            if not self.chunks:
                return {"status": "not_ready", "message": "База данных не загружена"}
            
            species_count = {}
            for chunk in self.chunks:
                species = chunk.get("species", "unknown")
                species_count[species] = species_count.get(species, 0) + 1
            
            return {
                "status": "ready",
                "num_chunks": len(self.chunks),
                "species_distribution": species_count,
                "index_initialized": self.index is not None
            }
