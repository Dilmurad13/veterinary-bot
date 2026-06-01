# Руководство по интеграции RAG системы

## ✅ Что было реализовано

### 1. RAG Сервис (`services/rag_service.py`)
- Парсинг базы знаний из `PROMT.md`
- Извлечение метаданных (вид животного, болезнь, симптомы, лечение)
- Создание эмбеддингов с помощью `sentence-transformers`
- FAISS индекс для быстрого поиска
- Гибридный поиск (метаданные + семантический)

### 2. Обновленный OpenAI Сервис (`services/openai_service.py`)
- Интеграция с RAG системой
- Методы для RAG анализа
- Поиск по симптомам
- Получение информации о болезнях

### 3. API Endpoints (`routers/rag.py`)
- `POST /api/rag/search` - поиск по запросу
- `POST /api/rag/search-by-symptoms` - поиск по симптомам
- `POST /api/rag/disease-info` - информация о болезни
- `GET /api/rag/stats` - статистика базы знаний
- `POST /api/rag/initialize` - инициализация системы

### 4. Обновленные зависимости (`requirements.txt`)
- `sentence-transformers==2.2.2`
- `faiss-cpu==1.7.4`
- `numpy==1.24.3`

## 🚀 Как использовать

### 1. Установка зависимостей
```bash
cd backend
pip install -r requirements.txt
```

### 2. Настройка переменных окружения
```bash
export OPENAI_API_KEY="your-openai-api-key"
```

### 3. Запуск API
```bash
uvicorn main:app --reload
```

### 4. Тестирование
```bash
# Тест RAG системы
python test_rag.py

# Демо бота
python example_bot_usage.py
```

## 📊 Структура данных

### Чанк болезни
```json
{
  "id": "cat_астма_кошек",
  "species": "cat",
  "disease": "Астма кошек",
  "description": "Описание болезни...",
  "symptoms": ["кашель", "одышка", "цианоз"],
  "treatment": "Лечение...",
  "body": "Полный текст чанка"
}
```

### Метаданные для поиска
```json
{
  "id": "cat_астма_кошек",
  "species": "cat",
  "disease": "Астма кошек",
  "has_description": true,
  "has_symptoms": true,
  "has_treatment": true,
  "keywords": ["FIV", "FIP", "Ancylostoma"]
}
```

## 🔍 Примеры API запросов

### Поиск по запросу
```bash
curl -X POST "http://localhost:8000/api/rag/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "кошка кашляет", "k": 3}'
```

### Поиск по симптомам
```bash
curl -X POST "http://localhost:8000/api/rag/search-by-symptoms" \
  -H "Content-Type: application/json" \
  -d '{"symptoms": ["кашель", "одышка"], "species": "cat"}'
```

### Информация о болезни
```bash
curl -X POST "http://localhost:8000/api/rag/disease-info" \
  -H "Content-Type: application/json" \
  -d '{"disease_name": "астма", "species": "cat"}'
```

## 🤖 Интеграция с ботом

### В handlers/dialog.py
```python
from services.rag_service import RAGService
from services.openai_service import OpenAIService

# Инициализация в начале файла
rag_service = RAGService("PROMT.md")
openai_service = OpenAIService(client, rag_service)

# В обработчике сообщений
async def process_user_message(message: str) -> str:
    result = await openai_service.analyze_with_rag(message, k=3)
    return result["answer"]
```

## 📈 Производительность

- **Загрузка базы**: ~1-2 секунды
- **Инициализация эмбеддингов**: ~10-15 секунд (только при первом запуске)
- **Поиск**: ~100-200ms
- **RAG анализ**: ~2-5 секунд

## 🔧 Настройка

### Изменение количества релевантных чанков
```python
# В коде
chunks = await rag_service.get_relevant_chunks(query, k=5)  # 5 чанков вместо 3

# В API
{"query": "кошка кашляет", "k": 5}
```

### Изменение модели эмбеддингов
```python
# В RAGService.__init__
self.model = SentenceTransformer("другая-модель")
```

## 🐛 Отладка

### Проверка загрузки базы знаний
```python
rag_service = RAGService("PROMT.md")
await rag_service.load_knowledge_base()
print(f"Загружено {len(rag_service.chunks)} чанков")
```

### Проверка инициализации эмбеддингов
```python
await rag_service.initialize_embeddings()
print(f"Индекс создан: {rag_service.index is not None}")
```

### Проверка поиска
```python
chunks = await rag_service.get_relevant_chunks("тест", k=3)
print(f"Найдено {len(chunks)} чанков")
```

## 📝 Логирование

Добавьте логирование в критических местах:

```python
import logging

logger = logging.getLogger(__name__)

# В RAGService
logger.info(f"Загружено {len(chunks)} чанков из базы знаний")
logger.info(f"Создан индекс с {len(embed_texts)} эмбеддингами")

# В OpenAIService
logger.info(f"RAG анализ завершен, найдено {len(relevant_chunks)} чанков")
```

## 🚨 Важные замечания

1. **Первая инициализация** может занять время из-за загрузки модели
2. **OpenAI API ключ** необходим для полной функциональности
3. **Память** - система загружает всю базу знаний в память
4. **Безопасность** - не ставьте диагнозы, только справочную информацию

## 🔄 Обновление базы знаний

При изменении `PROMT.md`:
1. Перезапустите приложение
2. Или вызовите `/api/rag/initialize` для переинициализации

## 📊 Мониторинг

Используйте `/api/rag/stats` для мониторинга:
- Количество загруженных чанков
- Распределение по видам животных
- Статус инициализации индекса
