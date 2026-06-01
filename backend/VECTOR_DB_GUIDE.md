# Руководство по векторной базе данных

## 🎯 Концепция

**Векторную базу создают ОДИН РАЗ**, а затем используют для быстрого поиска релевантных чанков. Это значительно ускоряет работу системы.

## 📁 Структура файлов

```
backend/
├── vector_storage/           # Директория векторной базы
│   ├── faiss_index.bin      # FAISS индекс
│   ├── embeddings.npy       # Матрица эмбеддингов
│   ├── metadata.json        # Метаданные чанков
│   ├── chunks.json          # Полные чанки
│   └── model_info.json      # Информация о модели
├── PROMT.md                 # Исходная база знаний
└── create_vector_db.py      # Скрипт создания базы
```

## 🚀 Создание векторной базы

### 1. Запуск скрипта создания
```bash
cd backend
python create_vector_db.py
```

### 2. Что происходит:
- Парсинг `PROMT.md`
- Создание эмбеддингов (модель `deepvk/USER-bge-m3`)
- Построение FAISS индекса
- Сохранение всех данных в `vector_storage/`

### 3. Результат:
```
✅ Векторная база данных успешно создана!
   📊 Статистика:
      - Модель: deepvk/USER-bge-m3
      - Размерность: 1024
      - Эмбеддингов: 29
      - Чанков: 29
      - Виды животных: ['cat', 'dog', 'horse', 'bird']
   📁 Файлы сохранены в: vector_storage
```

## ⚡ Использование векторной базы

### 1. Автоматическая загрузка
```python
from services.rag_service import RAGService

# RAG сервис автоматически загрузит векторную базу
rag_service = RAGService("PROMT.md", use_vector_storage=True)

# Поиск (база загружается автоматически)
chunks = await rag_service.get_relevant_chunks("кошка кашляет", k=3)
```

### 2. API сервер
```bash
# Запуск API (векторная база загружается автоматически)
uvicorn main:app --reload
```

### 3. Проверка статуса
```bash
curl http://localhost:8000/api/rag/stats
```

## 🔄 Жизненный цикл

### Создание (один раз)
```bash
python create_vector_db.py
```

### Использование (каждый раз)
```python
# Автоматическая загрузка из vector_storage/
rag_service = RAGService("PROMT.md", use_vector_storage=True)
chunks = await rag_service.get_relevant_chunks(query, k=3)
```

### Обновление (при изменении PROMT.md)
```bash
# Удалить старую базу
rm -rf vector_storage/

# Создать новую
python create_vector_db.py
```

## 📊 Преимущества векторного хранилища

### Скорость
- **Создание**: ~10-15 секунд (один раз)
- **Загрузка**: ~1-2 секунды
- **Поиск**: ~100-200ms

### Память
- **В памяти**: Только загруженные данные
- **На диске**: Полная база в `vector_storage/`
- **Модель**: Загружается только при необходимости

### Надежность
- **Персистентность**: Данные сохраняются между перезапусками
- **Восстановление**: Автоматическая загрузка при старте
- **Резервное копирование**: Копируйте папку `vector_storage/`

## 🛠️ API Endpoints

### Статистика базы
```bash
GET /api/rag/stats
```

Ответ:
```json
{
  "status": "ready",
  "total_chunks": 29,
  "species_distribution": {
    "cat": 8,
    "dog": 7,
    "horse": 8,
    "bird": 6
  },
  "index_initialized": true,
  "model_name": "deepvk/USER-bge-m3",
  "embedding_dim": 1024,
  "storage_dir": "vector_storage"
}
```

### Поиск
```bash
POST /api/rag/search
{
  "query": "кошка кашляет",
  "k": 3
}
```

### Инициализация (пересоздание)
```bash
POST /api/rag/initialize
```

## 🔧 Настройка

### Изменение директории хранения
```python
from services.vector_storage import VectorStorage

# Создание с кастомной директорией
vector_storage = VectorStorage("custom_vector_db")
rag_service = RAGService("PROMT.md", use_vector_storage=True)
rag_service.vector_storage = vector_storage
```

### Отключение векторного хранилища
```python
# Использование старого подхода (в памяти)
rag_service = RAGService("PROMT.md", use_vector_storage=False)
```

## 🐛 Отладка

### Проверка существования базы
```python
from services.vector_storage import VectorStorage

storage = VectorStorage()
if storage.load_vector_database():
    print("✅ База найдена")
    info = storage.get_database_info()
    print(f"Чанков: {info['num_chunks']}")
else:
    print("❌ База не найдена")
```

### Пересоздание базы
```bash
# Удаление старой базы
rm -rf vector_storage/

# Создание новой
python create_vector_db.py
```

### Проверка файлов
```bash
ls -la vector_storage/
# Должны быть: faiss_index.bin, embeddings.npy, metadata.json, chunks.json, model_info.json
```

## 📈 Мониторинг

### Размер файлов
```bash
du -sh vector_storage/
# Примерно: 50-100 MB
```

### Время загрузки
```python
import time

start = time.time()
rag_service = RAGService("PROMT.md", use_vector_storage=True)
await rag_service.load_knowledge_base()
load_time = time.time() - start
print(f"Время загрузки: {load_time:.2f} секунд")
```

### Производительность поиска
```python
import time

start = time.time()
chunks = await rag_service.get_relevant_chunks("тест", k=3)
search_time = time.time() - start
print(f"Время поиска: {search_time*1000:.1f}ms")
```

## 🚨 Важные замечания

1. **Первый запуск**: Создание базы займет 10-15 секунд
2. **Последующие запуски**: Загрузка займет 1-2 секунды
3. **Обновление базы**: При изменении `PROMT.md` пересоздайте базу
4. **Резервное копирование**: Сохраняйте папку `vector_storage/`
5. **Права доступа**: Убедитесь, что приложение может писать в `vector_storage/`

## 🔄 Миграция с старой системы

### Если у вас уже есть RAG система:
1. Остановите приложение
2. Запустите `python create_vector_db.py`
3. Перезапустите приложение
4. Система автоматически переключится на векторное хранилище

### Обратная совместимость:
```python
# Старый подход (в памяти)
rag_service = RAGService("PROMT.md", use_vector_storage=False)

# Новый подход (векторное хранилище)
rag_service = RAGService("PROMT.md", use_vector_storage=True)
```

## 📝 Логи

При использовании векторного хранилища вы увидите:
```
✅ Векторная база загружена из хранилища
   - Модель: deepvk/USER-bge-m3
   - Размерность: 1024
   - Количество эмбеддингов: 29
   - Чанков: 29
```

При первом создании:
```
📚 Векторная база не найдена, создаем новую...
📚 Загружено 29 чанков из базы знаний
🔍 Создание эмбеддингов и индекса...
✅ Векторная база создана и сохранена с 29 эмбеддингами
```
