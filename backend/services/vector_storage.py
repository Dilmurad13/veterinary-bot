"""
Сервис для сохранения и загрузки векторной базы данных.
"""
import pickle
import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Optional, Tuple
# import faiss
# from sentence_transformers import SentenceTransformer

# Временные заглушки для тестирования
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

class SentenceTransformer:
    def __init__(self, model_name):
        self.model_name = model_name
        print(f"Заглушка SentenceTransformer для модели: {model_name}")
    
    def encode(self, texts):
        import random
        return [[random.random() for _ in range(1024)] for _ in texts]


class VectorStorage:
    """Сервис для работы с векторной базой данных."""
    
    def __init__(self, storage_dir: str = "vector_storage"):
        """
        Инициализация сервиса.
        
        Args:
            storage_dir: Директория для хранения векторной базы
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        
        # Пути к файлам
        self.index_path = self.storage_dir / "faiss_index.bin"
        self.embeddings_path = self.storage_dir / "embeddings.npy"
        self.metadata_path = self.storage_dir / "metadata.json"
        self.chunks_path = self.storage_dir / "chunks.json"
        self.model_path = self.storage_dir / "model_info.json"
        
        # Данные
        self.index = None
        self.embeddings = None
        self.metadata = []
        self.chunks = []
        self.embed_ids = []
        self.model = None
        self.model_name = None
    
    def save_vector_database(
        self, 
        index: faiss.Index,
        embeddings: np.ndarray,
        metadata: List[Dict],
        chunks: List[Dict],
        embed_ids: List[str],
        model_name: str
    ) -> None:
        """
        Сохранение векторной базы данных.
        
        Args:
            index: FAISS индекс
            embeddings: Матрица эмбеддингов
            metadata: Метаданные чанков
            chunks: Полные чанки
            embed_ids: ID эмбеддингов
            model_name: Название модели
        """
        try:
            # Сохранение FAISS индекса
            faiss.write_index(index, str(self.index_path))
            
            # Сохранение эмбеддингов
            np.save(self.embeddings_path, embeddings)
            
            # Сохранение метаданных
            with open(self.metadata_path, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)
            
            # Сохранение чанков
            with open(self.chunks_path, 'w', encoding='utf-8') as f:
                json.dump(chunks, f, ensure_ascii=False, indent=2)
            
            # Сохранение информации о модели
            model_info = {
                "model_name": model_name,
                "embedding_dim": embeddings.shape[1],
                "num_embeddings": len(embeddings),
                "created_at": str(Path().cwd())
            }
            with open(self.model_path, 'w', encoding='utf-8') as f:
                json.dump(model_info, f, ensure_ascii=False, indent=2)
            
            print(f"✅ Векторная база сохранена в {self.storage_dir}")
            print(f"   - Индекс: {self.index_path}")
            print(f"   - Эмбеддинги: {self.embeddings_path}")
            print(f"   - Метаданные: {self.metadata_path}")
            print(f"   - Чанки: {self.chunks_path}")
            
        except Exception as e:
            raise Exception(f"Ошибка сохранения векторной базы: {str(e)}")
    
    def load_vector_database(self) -> bool:
        """
        Загрузка векторной базы данных.
        
        Returns:
            True если загрузка успешна, False иначе
        """
        try:
            # Проверка существования файлов
            if not all([
                self.index_path.exists(),
                self.embeddings_path.exists(),
                self.metadata_path.exists(),
                self.chunks_path.exists(),
                self.model_path.exists()
            ]):
                print("❌ Файлы векторной базы не найдены")
                return False
            
            # Загрузка FAISS индекса
            self.index = faiss.read_index(str(self.index_path))
            
            # Загрузка эмбеддингов
            self.embeddings = np.load(self.embeddings_path)
            
            # Загрузка метаданных
            with open(self.metadata_path, 'r', encoding='utf-8') as f:
                self.metadata = json.load(f)
            
            # Загрузка чанков
            with open(self.chunks_path, 'r', encoding='utf-8') as f:
                self.chunks = json.load(f)
            
            # Загрузка информации о модели
            with open(self.model_path, 'r', encoding='utf-8') as f:
                model_info = json.load(f)
                self.model_name = model_info["model_name"]
            
            # Создание маппинга ID
            self.embed_ids = [meta["id"] for meta in self.metadata]
            
            print(f"✅ Векторная база загружена из {self.storage_dir}")
            print(f"   - Модель: {self.model_name}")
            print(f"   - Размерность: {self.embeddings.shape[1]}")
            print(f"   - Количество эмбеддингов: {len(self.embeddings)}")
            print(f"   - Чанков: {len(self.chunks)}")
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка загрузки векторной базы: {str(e)}")
            return False
    
    def load_model(self) -> bool:
        """
        Загрузка модели для создания эмбеддингов.
        
        Returns:
            True если загрузка успешна, False иначе
        """
        try:
            if not self.model_name:
                print("❌ Информация о модели не найдена")
                return False
            
            self.model = SentenceTransformer(self.model_name)
            print(f"✅ Модель {self.model_name} загружена")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка загрузки модели: {str(e)}")
            return False
    
    def is_database_ready(self) -> bool:
        """
        Проверка готовности векторной базы.
        
        Returns:
            True если база готова к использованию
        """
        return (
            self.index is not None and
            self.embeddings is not None and
            len(self.metadata) > 0 and
            len(self.chunks) > 0
        )
    
    def get_database_info(self) -> Dict:
        """
        Получение информации о векторной базе.
        
        Returns:
            Словарь с информацией о базе
        """
        if not self.is_database_ready():
            return {"status": "not_ready", "message": "База данных не загружена"}
        
        # Подсчет по видам животных
        species_count = {}
        for chunk in self.chunks:
            species = chunk.get("species", "unknown")
            species_count[species] = species_count.get(species, 0) + 1
        
        return {
            "status": "ready",
            "model_name": self.model_name,
            "embedding_dim": self.embeddings.shape[1],
            "num_embeddings": len(self.embeddings),
            "num_chunks": len(self.chunks),
            "species_distribution": species_count,
            "storage_dir": str(self.storage_dir)
        }
    
    def search_similar(self, query: str, k: int = 3) -> List[Dict]:
        """
        Поиск похожих чанков.
        
        Args:
            query: Поисковый запрос
            k: Количество результатов
            
        Returns:
            Список релевантных чанков
        """
        if not self.is_database_ready():
            raise Exception("Векторная база не готова")
        
        if not self.model:
            raise Exception("Модель не загружена")
        
        # Создание эмбеддинга запроса
        query_embedding = self.model.encode([query], normalize_embeddings=True)
        
        # Поиск в индексе
        distances, indices = self.index.search(query_embedding, k)
        
        # Получение результатов
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.chunks):
                chunk = self.chunks[idx]
                chunk["similarity_score"] = float(distances[0][i])
                results.append(chunk)
        
        return results
    
    def get_chunk_by_id(self, chunk_id: str) -> Optional[Dict]:
        """
        Получение чанка по ID.
        
        Args:
            chunk_id: ID чанка
            
        Returns:
            Чанк или None
        """
        for chunk in self.chunks:
            if chunk.get("id") == chunk_id:
                return chunk
        return None
    
    def cleanup(self) -> None:
        """Очистка векторной базы из памяти."""
        self.index = None
        self.embeddings = None
        self.metadata = []
        self.chunks = []
        self.embed_ids = []
        self.model = None
        print("🧹 Векторная база очищена из памяти")
