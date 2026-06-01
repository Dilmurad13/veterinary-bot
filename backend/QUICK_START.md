# 🚀 Быстрый старт

## Windows

### 1. Установка и создание векторной базы
```cmd
cd backend
setup_vector_db.bat
```

### 2. Запуск API
```cmd
run_api.bat
```

## Linux/Mac

### 1. Установка и создание векторной базы
```bash
cd backend
chmod +x setup_vector_db.sh
./setup_vector_db.sh
```

### 2. Запуск API
```bash
chmod +x run_api.sh
./run_api.sh
```

## Ручная установка

### 1. Виртуальное окружение
```bash
cd backend
python -m venv venv
```

### 2. Активация (Windows)
```cmd
venv\Scripts\activate
```

### 3. Активация (Linux/Mac)
```bash
source venv/bin/activate
```

### 4. Установка пакетов
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Создание векторной базы
```bash
python create_vector_db.py
```

### 6. Запуск API
```bash
uvicorn main:app --reload
```

## Проверка

- API: http://localhost:8000
- Документация: http://localhost:8000/docs
- Статистика: http://localhost:8000/api/rag/stats

## Что происходит

1. **Создается виртуальное окружение** (изолированная среда Python)
2. **Устанавливаются пакеты** (sentence-transformers, faiss-cpu, numpy)
3. **Создается векторная база** (один раз, ~10-15 сек)
4. **Запускается API сервер** (быстрая загрузка ~1-2 сек)

## Время установки

- **Первый раз**: ~3-6 минут
- **Последующие запуски**: ~4-6 секунд

## Проблемы?

Смотрите [INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) для подробной диагностики.
