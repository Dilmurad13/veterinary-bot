"""
FastAPI приложение для ветеринарного Telegram-бота.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database.connection import init_db
from routers import dialog, appointments, client_data, rag


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения."""
    # Инициализация базы данных при запуске
    await init_db()
    yield
    # Очистка ресурсов при завершении


app = FastAPI(
    title="Veterinary Bot API",
    description="API для ветеринарного Telegram-бота",
    version="1.0.0",
    lifespan=lifespan
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(dialog.router, prefix="/api", tags=["dialog"])
app.include_router(appointments.router, prefix="/api", tags=["appointments"])
app.include_router(client_data.router, prefix="/api", tags=["client-data"])
app.include_router(rag.router, prefix="/api", tags=["rag"])


@app.get("/")
async def root():
    """Корневой эндпоинт."""
    return {"message": "Veterinary Bot API is running"}


@app.get("/health")
async def health_check():
    """Проверка состояния API."""
    return {"status": "healthy"}