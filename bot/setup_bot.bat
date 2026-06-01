@echo off
REM Скрипт для настройки и запуска Telegram бота

echo 🤖 Настройка Telegram бота
echo ========================

REM Создание виртуального окружения для бота
echo 📦 Создание виртуального окружения для бота...
python -m venv venv

REM Активация виртуального окружения
echo 🔧 Активация виртуального окружения...
call venv\Scripts\activate

REM Обновление pip
echo ⬆️  Обновление pip...
python -m pip install --upgrade pip

REM Установка зависимостей
echo 📚 Установка зависимостей...
pip install -r requirements.txt

REM Создание .env файла
echo ⚙️  Создание файла конфигурации...
if not exist .env (
    copy env_example.txt .env
    echo ✅ Файл .env создан. Отредактируйте его и добавьте токен бота.
    echo.
    echo 📝 Инструкции:
    echo 1. Получите токен бота у @BotFather в Telegram
    echo 2. Откройте файл .env
    echo 3. Замените your_telegram_bot_token_here на ваш токен
    echo 4. Сохраните файл
    echo 5. Запустите: run_bot.bat
    echo.
    pause
) else (
    echo ✅ Файл .env уже существует
)

echo 🎉 Настройка завершена!
echo Для запуска бота используйте: run_bot.bat
