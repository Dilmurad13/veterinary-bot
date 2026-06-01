@echo off
echo Установка пакетов в виртуальное окружение...

REM Активация виртуального окружения
call venv\Scripts\activate.bat

REM Обновление pip
echo Обновление pip...
python -m pip install --upgrade pip

REM Установка пакетов по одному
echo Установка numpy...
pip install numpy==1.24.3

echo Установка sentence-transformers...
pip install sentence-transformers==2.2.2

echo Установка faiss-cpu...
pip install faiss-cpu==1.7.4

echo Установка остальных пакетов...
pip install -r requirements.txt

echo Проверка установки...
python -c "import numpy; print('numpy:', numpy.__version__)"
python -c "import sentence_transformers; print('sentence-transformers: OK')"
python -c "import faiss; print('faiss: OK')"

echo Установка завершена!
pause
