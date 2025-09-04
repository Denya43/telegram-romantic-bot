"""
Validation Utilities
Утилиты для валидации данных.
"""

import re
from typing import Optional


def validate_telegram_token(token: str) -> bool:
    """
    Валидация токена Telegram бота.
    
    Args:
        token: Токен для валидации
        
    Returns:
        True если токен валидный, False иначе
    """
    if not token:
        return False
    
    # Telegram bot token format: 123456789:ABCdefGHIjklMNOpqrsTUVwxyz
    pattern = r'^\d{8,10}:[A-Za-z0-9_-]{35}$'
    return bool(re.match(pattern, token))


def validate_provider_token(token: str) -> bool:
    """
    Валидация токена провайдера платежей.
    
    Args:
        token: Токен для валидации
        
    Returns:
        True если токен валидный, False иначе
    """
    if not token:
        return False
    
    # Provider token format: 123456789:TEST:ABCdefGHIjklMNOpqrsTUVwxyz
    pattern = r'^\d{8,10}:(TEST|LIVE):[A-Za-z0-9_-]{35}$'
    return bool(re.match(pattern, token))


def validate_tokens(bot_token: str, provider_token: str) -> tuple[bool, Optional[str]]:
    """
    Валидация токенов бота и провайдера платежей.
    
    Args:
        bot_token: Токен Telegram бота
        provider_token: Токен провайдера платежей
        
    Returns:
        Кортеж (is_valid, error_message)
    """
    if not validate_telegram_token(bot_token):
        return False, "Неверный формат токена Telegram бота"
    
    if not validate_provider_token(provider_token):
        return False, "Неверный формат токена провайдера платежей"
    
    return True, None


def validate_user_id(user_id: int) -> bool:
    """
    Валидация ID пользователя Telegram.
    
    Args:
        user_id: ID пользователя
        
    Returns:
        True если ID валидный, False иначе
    """
    return isinstance(user_id, int) and user_id > 0


def validate_message_text(text: str) -> bool:
    """
    Валидация текста сообщения.
    
    Args:
        text: Текст сообщения
        
    Returns:
        True если текст валидный, False иначе
    """
    if not text:
        return False
    
    # Проверка длины сообщения (максимум 4096 символов для Telegram)
    if len(text) > 4096:
        return False
    
    return True
