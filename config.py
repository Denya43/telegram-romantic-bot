"""
Configuration file for the Telegram Romantic Bot.
Contains all configurable parameters and settings.
"""

import os
from typing import Dict, Any

class BotConfig:
    """Configuration class for the bot."""
    
    # Model Configuration
    DEFAULT_MODEL_NAME = "ai-forever/rugpt3large_based_on_gpt2"
    MAX_NEW_TOKENS = 200
    MAX_LENGTH = 512
    TEMPERATURE = 0.8
    TOP_P = 0.9
    REPETITION_PENALTY = 1.1
    
    # Quantization Settings
    LOAD_IN_8BIT = True
    LLM_INT8_THRESHOLD = 6.0
    
    # Conversation Management
    MAX_CONVERSATION_LENGTH = 20
    MAX_CONTEXT_MESSAGES = 10
    
    # Bot Settings
    DONATION_AMOUNTS = [100, 500]  # In rubles
    CURRENCY = "RUB"
    
    # Logging
    LOG_LEVEL = "INFO"
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    @classmethod
    def get_model_config(cls) -> Dict[str, Any]:
        """Get model configuration dictionary."""
        return {
            "model_name": os.getenv("MODEL_NAME", cls.DEFAULT_MODEL_NAME),
            "max_new_tokens": cls.MAX_NEW_TOKENS,
            "max_length": cls.MAX_LENGTH,
            "temperature": cls.TEMPERATURE,
            "top_p": cls.TOP_P,
            "repetition_penalty": cls.REPETITION_PENALTY,
            "load_in_8bit": cls.LOAD_IN_8BIT,
            "llm_int8_threshold": cls.LLM_INT8_THRESHOLD
        }
    
    @classmethod
    def get_conversation_config(cls) -> Dict[str, int]:
        """Get conversation management configuration."""
        return {
            "max_history_length": int(os.getenv("MAX_CONVERSATION_LENGTH", cls.MAX_CONVERSATION_LENGTH)),
            "max_context_messages": cls.MAX_CONTEXT_MESSAGES
        }
    
    @classmethod
    def get_payment_config(cls) -> Dict[str, Any]:
        """Get payment configuration."""
        return {
            "amounts": cls.DONATION_AMOUNTS,
            "currency": cls.CURRENCY
        }
