"""
Главный файл Telegram-бота.
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config.settings import settings
from handlers import start, symptoms, appointments, client_data

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Главная функция запуска бота."""
    
    # Проверка наличия токена
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN не установлен!")
        return
    
    # Создание бота и диспетчера
    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    
    # Регистрация роутеров
    dp.include_router(start.router)
    dp.include_router(symptoms.router)
    dp.include_router(appointments.router)
    dp.include_router(client_data.router)
    
    # Проверка подключения к API
    from services.api_client import APIClient
    api_client = APIClient()
    
    if await api_client.health_check():
        logger.info("✅ Подключение к API установлено")
    else:
        logger.warning("⚠️ Не удается подключиться к API бэкенда")
    
    try:
        logger.info("🚀 Запуск Telegram-бота...")
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"❌ Ошибка при запуске бота: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 Остановка бота...")
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")