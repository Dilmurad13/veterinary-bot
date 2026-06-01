@echo off
REM Скрипт для создания виртуального окружения и векторной базы данных (Windows)

echo 🚀 Настройка виртуального окружения и создание векторной базы данных
echo ==================================================================

REM Создание виртуального окружения
echo 📦 Создание виртуального окружения...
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

REM Проверка установки
echo ✅ Проверка установки...
python -c "import sentence_transformers, faiss, numpy; print('Все пакеты установлены успешно!')"

REM Создание векторной базы данных
echo 🔍 Создание векторной базы данных...
python create_vector_db.py

echo 🎉 Готово! Векторная база данных создана.
echo Для запуска API сервера:
echo   venv\Scripts\activate
echo   uvicorn main:app --reload

pause
