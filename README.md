# Ветеринарный Telegram-бот

Telegram-бот для анализа симптомов животных с интеграцией OpenAI и системой записи на прием.

## 🏗️ Архитектура

- **Backend (FastAPI)** - API для анализа симптомов и управления записями
- **Bot (aiogram)** - Telegram-бот для взаимодействия с пользователями
- **PostgreSQL** - База данных для хранения клиентов и записей

## 🛠️ Технологии

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy, OpenAI API
- **Bot**: Python 3.11+, aiogram 3.x
- **Database**: PostgreSQL
- **Infrastructure**: Docker & Docker Compose

## 📁 Структура проекта

```
diplom/
├── backend/                    # FastAPI приложение
│   ├── main.py                # Главный файл
│   ├── requirements.txt       # Зависимости
│   ├── database/             # Настройки БД
│   ├── models/               # Модели данных
│   ├── routers/              # API роутеры
│   ├── services/             # Сервисы
│   └── knowledge_base/       # База знаний
├── bot/                      # Telegram-бот
│   ├── bot.py               # Главный файл
│   ├── requirements.txt     # Зависимости
│   ├── config/             # Конфигурация
│   ├── handlers/           # Обработчики команд
│   └── services/           # Сервисы
├── docker-compose.yml      # Docker Compose
└── env.example            # Пример переменных окружения
```

## 🚀 Быстрый старт

### 1. Настройка переменных окружения

Скопируйте файл с примером переменных окружения:

```bash
cp env.example .env
```

Отредактируйте `.env` файл:

```env
# База данных
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/veterinary_bot

# OpenAI API
OPENAI_API_KEY=your_openai_api_key_here

# Telegram Bot
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# Настройки приложения
DEBUG=True
HOST=0.0.0.0
PORT=8000
```

### 2. Запуск с Docker Compose

```bash
docker-compose up --build
```

Это запустит:
- PostgreSQL базу данных
- FastAPI бэкенд на порту 8000
- Telegram-бота

### 3. Проверка работы

- **API документация**: http://localhost:8000/docs
- **Health check**: http://localhost:8000/health
- **Telegram-бот**: Найдите вашего бота в Telegram и отправьте `/start`

## 📋 Функциональность

### 🔍 Анализ симптомов
- Интерактивный диалог для сбора информации о животном
- Анализ симптомов с помощью OpenAI
- Предоставление рекомендаций и оценка срочности

### 📅 Система записи на прием
- Просмотр доступных дат и времени
- Создание записи на прием
- Управление записями

### 📊 Управление данными
- Сохранение данных о клиентах в PostgreSQL
- Экспорт данных клиентов в Excel
- API для получения списка клиентов

## 🔧 API Endpoints

- `POST /api/dialog` - Анализ симптомов через OpenAI
- `GET /api/appointments` - Получение доступного времени
- `POST /api/appointment/create` - Создание записи
- `GET /api/client-data` - Экспорт данных в Excel
- `GET /api/client-data/list` - Получение списка клиентов

## 🔑 Настройка

### OpenAI
1. Получите API ключ на https://platform.openai.com/
2. Добавьте ключ в файл `.env`

### Telegram-бот
1. Создайте бота через @BotFather в Telegram
2. Получите токен бота
3. Добавьте токен в файл `.env`

## 🐛 Устранение неполадок

- **Проблемы с API**: Проверьте, что бэкенд запущен на порту 8000
- **Проблемы с БД**: Проверьте, что PostgreSQL запущен
- **Проблемы с OpenAI**: Проверьте корректность API ключа

## 📄 Лицензия

Этот проект создан в образовательных целях.