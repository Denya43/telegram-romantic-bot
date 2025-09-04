#!/usr/bin/env python3
"""
Main Entry Point
Главная точка входа для запуска Telegram Romantic Bot.
"""

import os
import asyncio
import logging
from dotenv import load_dotenv

from src.telegram import TelegramRomanticBot

# Загрузка переменных окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def main():
    """Главная функция для запуска бота."""
    logger.info("Запуск Telegram Romantic Bot...")
    
    # Получение токенов из переменных окружения
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    provider_token = os.getenv("TELEGRAM_PROVIDER_TOKEN")
    
    if not bot_token:
        raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")
    
    if not provider_token:
        raise ValueError("TELEGRAM_PROVIDER_TOKEN environment variable is required")
    
    # Создание и запуск бота
    bot = TelegramRomanticBot(bot_token, provider_token)
    
    try:
        await bot.run()
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        raise
    finally:
        await bot.shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Программа завершена пользователем")
    except Exception as e:
        logger.error(f"Фатальная ошибка: {e}")
        exit(1)
