@echo off
REM Скрипт для запуска Telegram бота

echo 🤖 Запуск Telegram бота
echo =====================

REM Активация виртуального окружения
echo 🔧 Активация виртуального окружения...
call venv\Scripts\activate

REM Проверка .env файла
if not exist .env (
    echo ❌ Файл .env не найден!
    echo Запустите сначала: setup_bot.bat
    pause
    exit /b 1
)

REM Проверка токена
findstr "your_telegram_bot_token_here" .env >nul
if %errorlevel% == 0 (
    echo ❌ Токен бота не настроен!
    echo Отредактируйте файл .env и добавьте токен от @BotFather
    pause
    exit /b 1
)

REM Запуск бота
echo 🚀 Запуск бота...
echo Убедитесь, что backend API запущен на http://localhost:8000
echo.
python bot.py
