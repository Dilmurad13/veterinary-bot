"""
Middleware для передачи API клиента в обработчики.
"""
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable


class APIMiddleware(BaseMiddleware):
    """Middleware для передачи API клиента в обработчики."""
    
    def __init__(self, api_client):
        """
        Инициализация middleware.
        
        Args:
            api_client: Экземпляр API клиента
        """
        self.api_client = api_client
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        """
        Обработка события с передачей API клиента.
        
        Args:
            handler: Обработчик события
            event: Событие (Message или CallbackQuery)
            data: Данные события
            
        Returns:
            Результат обработки
        """
        data["api_client"] = self.api_client
        return await handler(event, data)
