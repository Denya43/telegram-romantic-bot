"""
Local LLM Implementation
Реализация локальной языковой модели с квантованием для экономии памяти GPU.
"""

import logging
from typing import Optional

import torch
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    BitsAndBytesConfig,
    pipeline
)

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from config import BotConfig

logger = logging.getLogger(__name__)


class LocalLLM:
    """Класс для работы с локальной языковой моделью."""
    
    def __init__(self, model_name: Optional[str] = None):
        """
        Инициализация LLM.
        
        Args:
            model_name: Название модели (по умолчанию из конфига)
        """
        self.model_name = model_name or BotConfig.DEFAULT_MODEL_NAME
        self.tokenizer = None
        self.model = None
        self.pipeline = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._is_loaded = False
        
    def load_model(self) -> None:
        """Загрузка модели с квантованием для экономии памяти GPU."""
        try:
            logger.info(f"Загрузка модели: {self.model_name}")
            logger.info(f"Используемое устройство: {self.device}")
            
            # Загрузка токенизатора
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                padding_side="left"
            )
            
            # Добавление pad токена если его нет
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Загрузка модели без квантования (для совместимости)
            logger.info("Загрузка модели без квантования для совместимости")
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                device_map="auto",
                torch_dtype=torch.float16,
                trust_remote_code=True
            )
            
            # Создание пайплайна для генерации текста
            self.pipeline = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device_map="auto",
                max_new_tokens=BotConfig.MAX_NEW_TOKENS,
                do_sample=True,
                temperature=BotConfig.TEMPERATURE,
                top_p=BotConfig.TOP_P,
                repetition_penalty=BotConfig.REPETITION_PENALTY,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            self._is_loaded = True
            logger.info("Модель успешно загружена!")
            
        except Exception as e:
            logger.error(f"Ошибка при загрузке модели: {e}")
            raise
    
    def generate_response(self, prompt: str, max_length: Optional[int] = None) -> str:
        """
        Генерация ответа с помощью локальной LLM.
        
        Args:
            prompt: Промпт для генерации
            max_length: Максимальная длина ответа
            
        Returns:
            Сгенерированный ответ
        """
        try:
            if not self._is_loaded:
                raise RuntimeError("Модель не загружена. Сначала вызовите load_model().")
            
            max_length = max_length or BotConfig.MAX_LENGTH
            
            # Генерация ответа
            result = self.pipeline(
                prompt,
                max_length=max_length,
                num_return_sequences=1,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            # Извлечение сгенерированного текста
            generated_text = result[0]['generated_text']
            
            # Удаление оригинального промпта из ответа
            response = generated_text[len(prompt):].strip()
            
            return response if response else "Извините, я не могу сформулировать ответ..."
            
        except Exception as e:
            logger.error(f"Ошибка при генерации ответа: {e}")
            return "Произошла ошибка при генерации ответа. Попробуйте еще раз."
    
    def is_loaded(self) -> bool:
        """Проверка, загружена ли модель."""
        return self._is_loaded
    
    def get_model_info(self) -> dict:
        """Получение информации о модели."""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "is_loaded": self._is_loaded,
            "cuda_available": torch.cuda.is_available(),
            "cuda_device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0
        }
