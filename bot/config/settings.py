"""
Настройки конфигурации для Telegram-бота.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Настройки приложения."""
    
    # Telegram Bot
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    
    # API Backend
    API_BASE_URL: str = os.getenv("API_BASE_URL", "http://localhost:8000")
    
    # Настройки бота
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Сообщения
    WELCOME_MESSAGE = """
🐾 Добро пожаловать в ветеринарную клинику!

Я помогу вам с анализом симптомов вашего питомца и запишу на прием к ветеринару.

Выберите действие:
"""
    
    MAIN_MENU_MESSAGE = """
📋 Главное меню

Выберите действие:
"""
    
    SYMPTOMS_ANALYSIS_MESSAGE = """
🔍 Анализ симптомов

Для анализа симптомов вашего питомца мне нужна следующая информация:
"""
    
    APPOINTMENT_MESSAGE = """
📅 Запись на прием

Для записи на прием к ветеринару выберите удобное время:
"""


settings = Settings()