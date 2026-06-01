#!/bin/bash
# Скрипт для запуска API сервера в виртуальном окружении (Linux/Mac)

echo "🚀 Запуск API сервера"
echo "=================="

# Активация виртуального окружения
echo "🔧 Активация виртуального окружения..."
source venv/bin/activate

# Проверка существования векторной базы
if [ ! -d "vector_storage" ]; then
    echo "❌ Векторная база не найдена!"
    echo "Запустите сначала: ./setup_vector_db.sh"
    exit 1
fi

# Запуск API сервера
echo "🌐 Запуск API сервера..."
echo "Доступно по адресу: http://localhost:8000"
echo "Документация: http://localhost:8000/docs"
echo ""
uvicorn main:app --reload
