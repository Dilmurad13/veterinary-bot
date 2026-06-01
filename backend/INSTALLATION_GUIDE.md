# 🚀 Руководство по установке и настройке

## Windows

### 1. Создание виртуального окружения и векторной базы
```cmd
cd backend
setup_vector_db.bat
```

### 2. Запуск API сервера
```cmd
run_api.bat
```

## Linux/Mac

### 1. Создание виртуального окружения и векторной базы
```bash
cd backend
chmod +x setup_vector_db.sh
./setup_vector_db.sh
```

### 2. Запуск API сервера
```bash
chmod +x run_api.sh
./run_api.sh
```

## Ручная установка

### 1. Создание виртуального окружения
```bash
cd backend
python -m venv venv
```

### 2. Активация виртуального окружения

**Windows:**
```cmd
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 3. Установка зависимостей
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Создание векторной базы данных
```bash
python create_vector_db.py
```

### 5. Запуск API сервера
```bash
uvicorn main:app --reload
```

## Проверка установки

### Проверка пакетов
```bash
python -c "import sentence_transformers, faiss, numpy; print('✅ Все пакеты установлены!')"
```

### Проверка API
```bash
curl http://localhost:8000/api/rag/stats
```

### Проверка документации
Откройте в браузере: http://localhost:8000/docs

## Структура после установки

```
backend/
├── venv/                    # Виртуальное окружение
├── vector_storage/          # Векторная база данных
│   ├── faiss_index.bin
│   ├── embeddings.npy
│   ├── metadata.json
│   ├── chunks.json
│   └── model_info.json
├── PROMT.md                 # База знаний
├── setup_vector_db.bat      # Скрипт установки (Windows)
├── setup_vector_db.sh       # Скрипт установки (Linux/Mac)
├── run_api.bat              # Запуск API (Windows)
├── run_api.sh               # Запуск API (Linux/Mac)
└── create_vector_db.py      # Создание векторной базы
```

## Возможные проблемы

### 1. Ошибка "python не найден"
```bash
# Установите Python 3.8+ с https://python.org
# Или используйте python3 вместо python
python3 -m venv venv
```

### 2. Ошибка установки пакетов
```bash
# Обновите pip
python -m pip install --upgrade pip

# Установите пакеты по одному
pip install sentence-transformers
pip install faiss-cpu
pip install numpy
```

### 3. Ошибка "модуль не найден"
```bash
# Убедитесь, что виртуальное окружение активировано
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 4. Ошибка создания векторной базы
```bash
# Проверьте наличие файла PROMT.md
ls -la PROMT.md

# Проверьте права доступа
chmod 755 .
```

## Переустановка

### Полная переустановка
```bash
# Удаление виртуального окружения
rm -rf venv/
rm -rf vector_storage/

# Повторная установка
setup_vector_db.bat  # Windows
# или
./setup_vector_db.sh  # Linux/Mac
```

### Обновление зависимостей
```bash
# Активация окружения
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Обновление пакетов
pip install --upgrade -r requirements.txt
```

## Мониторинг

### Размер виртуального окружения
```bash
du -sh venv/
# Примерно: 500-1000 MB
```

### Размер векторной базы
```bash
du -sh vector_storage/
# Примерно: 50-100 MB
```

### Использование памяти
```bash
# Проверка процессов Python
ps aux | grep python
```

## Безопасность

### Переменные окружения
```bash
# Создайте файл .env
echo "OPENAI_API_KEY=your-api-key" > .env
```

### Права доступа
```bash
# Ограничьте доступ к виртуальному окружению
chmod 700 venv/
```

## Резервное копирование

### Сохранение векторной базы
```bash
# Создание архива
tar -czf vector_storage_backup.tar.gz vector_storage/

# Восстановление
tar -xzf vector_storage_backup.tar.gz
```

### Сохранение виртуального окружения
```bash
# Создание requirements.txt
pip freeze > requirements_backup.txt

# Восстановление
pip install -r requirements_backup.txt
```

## Логи

### Логи установки
```bash
# Перенаправление вывода в файл
setup_vector_db.bat > install.log 2>&1
```

### Логи API
```bash
# Запуск с логированием
uvicorn main:app --reload --log-level info
```

## Производительность

### Время установки
- Создание виртуального окружения: ~10 сек
- Установка пакетов: ~2-5 мин
- Создание векторной базы: ~10-15 сек
- **Общее время: ~3-6 мин**

### Время запуска
- Активация окружения: ~1 сек
- Загрузка векторной базы: ~1-2 сек
- Запуск API: ~2-3 сек
- **Общее время: ~4-6 сек**

## Поддержка

### Версии Python
- Python 3.8+
- Python 3.9 (рекомендуется)
- Python 3.10+
- Python 3.11+

### Операционные системы
- Windows 10/11
- Ubuntu 18.04+
- macOS 10.15+
- CentOS 7+

### Архитектуры
- x86_64 (рекомендуется)
- ARM64 (частичная поддержка)
