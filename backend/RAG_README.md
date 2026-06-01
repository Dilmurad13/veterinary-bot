# RAG Система для Ветеринарного Бота

## Описание

RAG (Retrieval-Augmented Generation) система для поиска релевантных чанков из базы знаний о болезнях животных. Система использует метатеги и семантический поиск для точного нахождения информации.

## Особенности

- **Метатеги**: Поиск по виду животного, названию болезни, симптомам
- **Семантический поиск**: Использование эмбеддингов для понимания контекста
- **Гибридный подход**: Комбинация метаданных и векторного поиска
- **Структурированные данные**: Автоматическое извлечение описания, симптомов, лечения

## Архитектура

```
RAGService
├── Парсинг PROMT.md
├── Извлечение метаданных
├── Создание эмбеддингов (sentence-transformers)
├── FAISS индекс
└── Гибридный поиск

OpenAIService
├── RAG анализ
├── Формирование контекста
└── Генерация ответов
```

## API Endpoints

### POST /api/rag/search
Поиск в базе знаний по запросу.

```json
{
  "query": "кошка кашляет",
  "k": 3
}
```

### POST /api/rag/search-by-symptoms
Поиск болезней по симптомам.

```json
{
  "symptoms": ["кашель", "одышка"],
  "species": "cat",
  "k": 3
}
```

### POST /api/rag/disease-info
Информация о конкретной болезни.

```json
{
  "disease_name": "астма",
  "species": "cat",
  "k": 3
}
```

### GET /api/rag/stats
Статистика базы знаний.

### POST /api/rag/initialize
Инициализация RAG системы.

## Использование

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

```bash
export OPENAI_API_KEY="your-openai-api-key"
```

### 3. Запуск тестов

```bash
cd backend
python test_rag.py
```

### 4. Запуск API

```bash
uvicorn main:app --reload
```

## Структура данных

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

### Метаданные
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

## Алгоритм поиска

1. **Токенизация запроса**: Разбиение на слова и нормализация
2. **Мета-фильтрация**: Поиск по виду животного, названию болезни, ключевым словам
3. **Векторное переранжирование**: Семантический поиск среди кандидатов
4. **Уникализация**: Удаление дубликатов и ограничение результата

## Модель эмбеддингов

- **Модель**: `deepvk/USER-bge-m3`
- **Размерность**: 1024
- **Нормализация**: Включена для cosine similarity
- **Языки**: Русский, английский

## Производительность

- **Загрузка базы**: ~1-2 секунды
- **Инициализация эмбеддингов**: ~10-15 секунд
- **Поиск**: ~100-200ms
- **RAG анализ**: ~2-5 секунд

## Примеры использования

### Python код

```python
from services.rag_service import RAGService
from services.openai_service import OpenAIService

# Инициализация
rag_service = RAGService("PROMT.md")
await rag_service.load_knowledge_base()
await rag_service.initialize_embeddings()

# Поиск
chunks = await rag_service.get_relevant_chunks("кошка кашляет", k=3)

# RAG анализ
openai_service = OpenAIService(client, rag_service)
result = await openai_service.analyze_with_rag("кошка кашляет", k=3)
```

### HTTP запросы

```bash
# Поиск по запросу
curl -X POST "http://localhost:8000/api/rag/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "кошка кашляет", "k": 3}'

# Поиск по симптомам
curl -X POST "http://localhost:8000/api/rag/search-by-symptoms" \
  -H "Content-Type: application/json" \
  -d '{"symptoms": ["кашель", "одышка"], "species": "cat"}'
```

## Мониторинг

- **Статистика**: `/api/rag/stats`
- **Логи**: В консоли приложения
- **Метрики**: Количество чанков, время поиска

## Ограничения

- Требует OpenAI API ключ для полной функциональности
- Первая инициализация может занять время
- Размер базы знаний ограничен памятью

## Развитие

- [ ] Кэширование результатов поиска
- [ ] Инкрементальное обновление индекса
- [ ] Поддержка дополнительных языков
- [ ] Веб-интерфейс для управления
