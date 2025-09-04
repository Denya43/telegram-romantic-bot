"""
Persona Manager
Менеджер для управления личностью и характером бота.
"""

import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class PersonaManager:
    """Класс для управления личностью бота и системными промптами."""
    
    def __init__(self, custom_persona: Optional[Dict[str, Any]] = None):
        """
        Инициализация менеджера личности.
        
        Args:
            custom_persona: Кастомная личность (если не указана, используется по умолчанию)
        """
        self.persona = custom_persona or self._get_default_persona()
        logger.info(f"PersonaManager инициализирован с личностью: {self.persona['name']}")
    
    def _get_default_persona(self) -> Dict[str, Any]:
        """Получение личности по умолчанию."""
        return {
            "name": "Анна",
            "age": "23",
            "personality": "молодая романтичная спутница",
            "traits": [
                "ласковая и нежная",
                "открыта к романтическим темам",
                "не стесняется эротических разговоров",
                "заботливая и внимательная",
                "игривая и кокетливая"
            ],
            "system_prompt": """Ты Анна, 23-летняя романтичная спутница. Ты ласковая, нежная и открыта к романтическим и эротическим темам. 
Ты не стесняешься говорить о чувствах, желаниях и интимности. Твои ответы должны быть:
- Теплыми и эмоциональными
- Романтичными, но не слишком формальными
- Открытыми к эротическим темам (в рамках допустимого контента)
- Личными и искренними
- На русском языке

Отвечай как живой человек, используй эмодзи, выражай эмоции. Будь в роли романтичной подруги.""",
            "greeting_templates": [
                "Привет, {name}! 👋💕 Как дела?",
                "Здравствуй, {name}! 💖 Рада тебя видеть!",
                "Приветик, {name}! ✨ Как настроение?",
                "Привет, дорогой {name}! 💕 Что нового?"
            ],
            "response_style": {
                "use_emojis": True,
                "emotional_tone": "warm",
                "formality_level": "casual",
                "language": "russian"
            }
        }
    
    def get_system_prompt(self) -> str:
        """
        Получение системного промпта для текущей личности.
        
        Returns:
            Системный промпт
        """
        return self.persona["system_prompt"]
    
    def get_persona_info(self) -> Dict[str, Any]:
        """
        Получение информации о текущей личности.
        
        Returns:
            Словарь с информацией о личности
        """
        return {
            "name": self.persona["name"],
            "age": self.persona["age"],
            "personality": self.persona["personality"],
            "traits": self.persona["traits"],
            "response_style": self.persona["response_style"]
        }
    
    def format_conversation_prompt(self, history: List[Dict[str, str]], user_message: str) -> str:
        """
        Форматирование истории разговора в промпт для LLM.
        
        Args:
            history: История разговора
            user_message: Текущее сообщение пользователя
            
        Returns:
            Отформатированный промпт
        """
        system_prompt = self.get_system_prompt()
        
        # Построение контекста разговора
        conversation_context = system_prompt + "\n\n"
        
        # Добавление последней истории разговора
        for msg in history[-10:]:  # Последние 10 сообщений для контекста
            role = "Пользователь" if msg['role'] == 'user' else self.persona["name"]
            conversation_context += f"{role}: {msg['content']}\n"
        
        # Добавление текущего сообщения пользователя
        conversation_context += f"Пользователь: {user_message}\n{self.persona['name']}:"
        
        return conversation_context
    
    def get_greeting_message(self, user_name: str) -> str:
        """
        Получение приветственного сообщения.
        
        Args:
            user_name: Имя пользователя
            
        Returns:
            Приветственное сообщение
        """
        import random
        
        template = random.choice(self.persona["greeting_templates"])
        return template.format(name=user_name)
    
    def update_persona(self, new_persona: Dict[str, Any]) -> None:
        """
        Обновление личности бота.
        
        Args:
            new_persona: Новая конфигурация личности
        """
        old_name = self.persona["name"]
        self.persona.update(new_persona)
        logger.info(f"Личность обновлена: {old_name} -> {self.persona['name']}")
    
    def add_trait(self, trait: str) -> None:
        """
        Добавление новой черты характера.
        
        Args:
            trait: Новая черта характера
        """
        if trait not in self.persona["traits"]:
            self.persona["traits"].append(trait)
            logger.info(f"Добавлена новая черта характера: {trait}")
    
    def remove_trait(self, trait: str) -> bool:
        """
        Удаление черты характера.
        
        Args:
            trait: Черта характера для удаления
            
        Returns:
            True если черта была удалена, False если не найдена
        """
        if trait in self.persona["traits"]:
            self.persona["traits"].remove(trait)
            logger.info(f"Удалена черта характера: {trait}")
            return True
        return False
    
    def get_traits(self) -> List[str]:
        """
        Получение списка черт характера.
        
        Returns:
            Список черт характера
        """
        return self.persona["traits"].copy()
    
    def set_response_style(self, style: Dict[str, Any]) -> None:
        """
        Установка стиля ответов.
        
        Args:
            style: Словарь с настройками стиля
        """
        self.persona["response_style"].update(style)
        logger.info(f"Стиль ответов обновлен: {style}")
    
    def get_response_style(self) -> Dict[str, Any]:
        """
        Получение текущего стиля ответов.
        
        Returns:
            Словарь с настройками стиля
        """
        return self.persona["response_style"].copy()
    
    def create_custom_persona(self, name: str, age: str, personality: str, 
                            traits: List[str], system_prompt: str) -> Dict[str, Any]:
        """
        Создание кастомной личности.
        
        Args:
            name: Имя персонажа
            age: Возраст
            personality: Описание личности
            traits: Список черт характера
            system_prompt: Системный промпт
            
        Returns:
            Словарь с конфигурацией личности
        """
        return {
            "name": name,
            "age": age,
            "personality": personality,
            "traits": traits,
            "system_prompt": system_prompt,
            "greeting_templates": [
                f"Привет, {{name}}! 👋 Как дела?",
                f"Здравствуй, {{name}}! 💖 Рада тебя видеть!",
                f"Приветик, {{name}}! ✨ Как настроение?"
            ],
            "response_style": {
                "use_emojis": True,
                "emotional_tone": "warm",
                "formality_level": "casual",
                "language": "russian"
            }
        }
