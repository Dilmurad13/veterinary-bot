@echo off
REM Скрипт для запуска API сервера в виртуальном окружении (Windows)

echo 🚀 Запуск API сервера
echo ==================

REM Активация виртуального окружения
echo 🔧 Активация виртуального окружения...
call venv\Scripts\activate

REM Проверка существования векторной базы
if not exist "vector_storage" (
    echo ❌ Векторная база не найдена!
    echo Запустите сначала: setup_vector_db.bat
    pause
    exit /b 1
)

REM Запуск API сервера
echo 🌐 Запуск API сервера...
echo Доступно по адресу: http://localhost:8000
echo Документация: http://localhost:8000/docs
echo.
uvicorn main:app --reload
