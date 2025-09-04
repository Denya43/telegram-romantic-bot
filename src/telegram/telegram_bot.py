"""
Telegram Bot Implementation
Основной класс для работы с Telegram Bot API.
"""

import logging
from typing import Optional

from telegram.ext import Application

from ..llm import LocalLLM
from ..conversation import ConversationManager
from ..persona import PersonaManager
from ..config import BotConfig
from .handlers import BotHandlers

logger = logging.getLogger(__name__)


class TelegramRomanticBot:
    """Основной класс Telegram бота для романтичных разговоров."""
    
    def __init__(self, token: str, provider_token: str):
        """
        Инициализация бота.
        
        Args:
            token: Токен Telegram бота
            provider_token: Токен провайдера платежей
        """
        self.token = token
        self.provider_token = provider_token
        
        # Инициализация компонентов
        self.conversation_manager = ConversationManager()
        self.llm = LocalLLM()
        self.persona_manager = PersonaManager()
        self.handlers = BotHandlers(
            conversation_manager=self.conversation_manager,
            llm=self.llm,
            persona_manager=self.persona_manager,
            provider_token=self.provider_token
        )
        
        self.application: Optional[Application] = None
        
        logger.info("TelegramRomanticBot инициализирован")
    
    async def initialize(self) -> None:
        """Инициализация бота и загрузка модели."""
        logger.info("Инициализация Telegram Romantic Bot...")
        
        try:
            # Загрузка LLM модели
            self.llm.load_model()
            
            # Создание приложения
            self.application = Application.builder().token(self.token).build()
            
            # Настройка обработчиков
            self.handlers.setup_handlers(self.application)
            
            logger.info("Бот успешно инициализирован!")
            
        except Exception as e:
            logger.error(f"Ошибка при инициализации бота: {e}")
            raise
    
    async def run(self) -> None:
        """Запуск бота."""
        if not self.application:
            await self.initialize()
        
        logger.info("Запуск бота...")
        try:
            await self.application.run_polling(drop_pending_updates=True)
        except Exception as e:
            logger.error(f"Ошибка при запуске бота: {e}")
            raise
    
    def get_bot_info(self) -> dict:
        """Получение информации о боте."""
        return {
            "model_info": self.llm.get_model_info(),
            "persona_info": self.persona_manager.get_persona_info(),
            "conversation_stats": self.conversation_manager.get_memory_usage(),
            "is_initialized": self.application is not None
        }
    
    async def shutdown(self) -> None:
        """Корректное завершение работы бота."""
        logger.info("Завершение работы бота...")
        
        if self.application:
            await self.application.stop()
            await self.application.shutdown()
        
        logger.info("Бот завершил работу")
