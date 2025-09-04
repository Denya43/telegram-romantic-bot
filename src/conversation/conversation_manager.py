"""
Conversation Manager
Менеджер для управления историей разговоров пользователей.
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime
from collections import deque

from ..config import BotConfig

logger = logging.getLogger(__name__)


class ConversationManager:
    """Класс для управления историей разговоров каждого пользователя."""
    
    def __init__(self, max_history_length: Optional[int] = None):
        """
        Инициализация менеджера разговоров.
        
        Args:
            max_history_length: Максимальная длина истории разговора
        """
        self.max_history_length = max_history_length or BotConfig.MAX_CONVERSATION_LENGTH
        self.conversations: Dict[int, deque] = {}
        logger.info(f"ConversationManager инициализирован с max_history_length={self.max_history_length}")
    
    def add_message(self, user_id: int, role: str, content: str) -> None:
        """
        Добавление сообщения в историю разговора пользователя.
        
        Args:
            user_id: ID пользователя
            role: Роль отправителя ('user' или 'assistant')
            content: Содержимое сообщения
        """
        if user_id not in self.conversations:
            self.conversations[user_id] = deque(maxlen=self.max_history_length)
            logger.debug(f"Создана новая история разговора для пользователя {user_id}")
        
        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        }
        
        self.conversations[user_id].append(message)
        logger.debug(f"Добавлено сообщение от {role} для пользователя {user_id}")
    
    def get_conversation_history(self, user_id: int) -> List[Dict[str, str]]:
        """
        Получение истории разговора пользователя.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Список сообщений в истории разговора
        """
        if user_id not in self.conversations:
            return []
        
        history = list(self.conversations[user_id])
        logger.debug(f"Получена история разговора для пользователя {user_id}: {len(history)} сообщений")
        return history
    
    def get_recent_messages(self, user_id: int, count: Optional[int] = None) -> List[Dict[str, str]]:
        """
        Получение последних сообщений из истории разговора.
        
        Args:
            user_id: ID пользователя
            count: Количество последних сообщений (по умолчанию из конфига)
            
        Returns:
            Список последних сообщений
        """
        count = count or BotConfig.MAX_CONTEXT_MESSAGES
        history = self.get_conversation_history(user_id)
        recent = history[-count:] if len(history) > count else history
        logger.debug(f"Получено {len(recent)} последних сообщений для пользователя {user_id}")
        return recent
    
    def clear_conversation(self, user_id: int) -> None:
        """
        Очистка истории разговора пользователя.
        
        Args:
            user_id: ID пользователя
        """
        if user_id in self.conversations:
            self.conversations[user_id].clear()
            logger.info(f"История разговора пользователя {user_id} очищена")
        else:
            logger.warning(f"Попытка очистить несуществующую историю для пользователя {user_id}")
    
    def get_conversation_stats(self, user_id: int) -> Dict[str, int]:
        """
        Получение статистики разговора пользователя.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Словарь со статистикой
        """
        if user_id not in self.conversations:
            return {"total_messages": 0, "user_messages": 0, "assistant_messages": 0}
        
        history = list(self.conversations[user_id])
        user_messages = sum(1 for msg in history if msg['role'] == 'user')
        assistant_messages = sum(1 for msg in history if msg['role'] == 'assistant')
        
        return {
            "total_messages": len(history),
            "user_messages": user_messages,
            "assistant_messages": assistant_messages
        }
    
    def get_all_users(self) -> List[int]:
        """
        Получение списка всех пользователей с активными разговорами.
        
        Returns:
            Список ID пользователей
        """
        return list(self.conversations.keys())
    
    def cleanup_empty_conversations(self) -> int:
        """
        Очистка пустых разговоров.
        
        Returns:
            Количество удаленных пустых разговоров
        """
        empty_users = [user_id for user_id, conv in self.conversations.items() if len(conv) == 0]
        
        for user_id in empty_users:
            del self.conversations[user_id]
        
        if empty_users:
            logger.info(f"Удалено {len(empty_users)} пустых разговоров")
        
        return len(empty_users)
    
    def get_memory_usage(self) -> Dict[str, int]:
        """
        Получение информации об использовании памяти.
        
        Returns:
            Словарь с информацией об использовании памяти
        """
        total_conversations = len(self.conversations)
        total_messages = sum(len(conv) for conv in self.conversations.values())
        
        return {
            "active_conversations": total_conversations,
            "total_messages": total_messages,
            "max_history_length": self.max_history_length
        }
