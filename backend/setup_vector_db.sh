#!/bin/bash
# Скрипт для создания виртуального окружения и векторной базы данных

echo "🚀 Настройка виртуального окружения и создание векторной базы данных"
echo "=================================================================="

# Создание виртуального окружения
echo "📦 Создание виртуального окружения..."
python -m venv venv

# Активация виртуального окружения
echo "🔧 Активация виртуального окружения..."
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# Обновление pip
echo "⬆️  Обновление pip..."
pip install --upgrade pip

# Установка зависимостей
echo "📚 Установка зависимостей..."
pip install -r requirements.txt

# Проверка установки
echo "✅ Проверка установки..."
python -c "import sentence_transformers, faiss, numpy; print('Все пакеты установлены успешно!')"

# Создание векторной базы данных
echo "🔍 Создание векторной базы данных..."
python create_vector_db.py

echo "🎉 Готово! Векторная база данных создана."
echo "Для запуска API сервера:"
echo "  source venv/bin/activate  # Linux/Mac"
echo "  # venv\Scripts\activate  # Windows"
echo "  uvicorn main:app --reload"
