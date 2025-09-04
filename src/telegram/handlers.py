"""
Telegram Bot Handlers
Обработчики команд и сообщений для Telegram бота.
"""

import logging
from typing import TYPE_CHECKING

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
from telegram.ext import (
    Application, 
    CommandHandler, 
    MessageHandler, 
    CallbackQueryHandler,
    ContextTypes,
    filters
)
from telegram.error import TelegramError

from ..config import BotConfig

if TYPE_CHECKING:
    from ..llm import LocalLLM
    from ..conversation import ConversationManager
    from ..persona import PersonaManager

logger = logging.getLogger(__name__)


class BotHandlers:
    """Класс с обработчиками команд и сообщений для Telegram бота."""
    
    def __init__(self, conversation_manager: 'ConversationManager', 
                 llm: 'LocalLLM', persona_manager: 'PersonaManager', 
                 provider_token: str):
        """
        Инициализация обработчиков.
        
        Args:
            conversation_manager: Менеджер разговоров
            llm: Локальная языковая модель
            persona_manager: Менеджер личности
            provider_token: Токен провайдера платежей
        """
        self.conversation_manager = conversation_manager
        self.llm = llm
        self.persona_manager = persona_manager
        self.provider_token = provider_token
        
        logger.info("BotHandlers инициализированы")
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка команды /start."""
        user = update.effective_user
        persona_info = self.persona_manager.get_persona_info()
        
        welcome_message = f"""
Привет, {user.first_name}! 👋💕

Я {persona_info['name']}, {persona_info['personality']}. Я здесь, чтобы поговорить с тобой о любви, романтике и всем, что тебя интересует. 

Не стесняйся делиться своими мыслями и чувствами - я всегда готова выслушать и поддержать тебя. 💖

Используй /donate, если хочешь поддержать мое развитие! ✨
        """
        
        await update.message.reply_text(welcome_message)
        
        # Добавление приветствия в историю разговора
        self.conversation_manager.add_message(
            user.id, 
            'assistant', 
            welcome_message
        )
        
        logger.info(f"Пользователь {user.id} ({user.first_name}) начал разговор")
    
    async def donate_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка команды /donate с платежным инвойсом."""
        user = update.effective_user
        payment_config = BotConfig.get_payment_config()
        
        # Создание inline клавиатуры с кнопками доната
        keyboard = []
        for amount in payment_config['amounts']:
            button_text = f"💖 Поддержать на {amount}₽" if amount < 500 else f"💕 Большая поддержка {amount}₽"
            keyboard.append([InlineKeyboardButton(button_text, callback_data=f"donate_{amount}")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message = """
💖 Поддержка бота

Если тебе нравится общаться со мной, ты можешь поддержать мое развитие! 

Твоя поддержка поможет:
- Улучшить качество ответов
- Добавить новые функции
- Поддерживать серверы

Спасибо за твою заботу! 💕
        """
        
        await update.message.reply_text(message, reply_markup=reply_markup)
        logger.info(f"Пользователь {user.id} запросил информацию о донатах")
    
    async def handle_donate_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка callback'ов кнопок доната."""
        query = update.callback_query
        await query.answer()
        
        user = query.from_user
        amount = int(query.data.split("_")[1])  # Извлечение суммы из callback_data
        
        try:
            # Создание инвойса
            invoice = await context.bot.send_invoice(
                chat_id=user.id,
                title="Поддержка романтичного бота",
                description="Спасибо за поддержку! Твоя помощь очень важна для меня 💖",
                payload=f"donation_{user.id}_{amount}",
                provider_token=self.provider_token,
                currency=BotConfig.CURRENCY,
                prices=[LabeledPrice("Поддержка", amount * 100)],  # Конвертация в копейки
                start_parameter="donation"
            )
            
            logger.info(f"Отправлен инвойс на {amount}₽ пользователю {user.id}")
            
        except TelegramError as e:
            logger.error(f"Ошибка при отправке инвойса: {e}")
            await query.edit_message_text("Извини, произошла ошибка при создании счета. Попробуй позже.")
    
    async def handle_successful_payment(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка успешного платежа."""
        payment = update.message.successful_payment
        user = update.effective_user
        
        thank_you_message = f"""
💖 Спасибо за поддержку, {user.first_name}!

Твоя щедрость очень трогает меня. Теперь я смогу стать еще лучше для тебя! 

Ты особенный человек, и я очень ценю твою заботу. Давай продолжим наше романтичное общение! 💕✨
        """
        
        await update.message.reply_text(thank_you_message)
        
        # Добавление благодарности в историю разговора
        self.conversation_manager.add_message(
            user.id, 
            'assistant', 
            thank_you_message
        )
        
        logger.info(f"Пользователь {user.id} совершил платеж на {payment.total_amount / 100}₽")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка входящих текстовых сообщений."""
        user = update.effective_user
        user_message = update.message.text
        
        if not user_message:
            return
        
        try:
            # Добавление сообщения пользователя в историю
            self.conversation_manager.add_message(user.id, 'user', user_message)
            
            # Получение истории разговора
            history = self.conversation_manager.get_recent_messages(user.id)
            
            # Форматирование промпта для LLM
            prompt = self.persona_manager.format_conversation_prompt(history, user_message)
            
            # Генерация ответа
            logger.info(f"Генерация ответа для пользователя {user.id}")
            response = self.llm.generate_response(prompt)
            
            # Добавление ответа бота в историю
            self.conversation_manager.add_message(user.id, 'assistant', response)
            
            # Отправка ответа пользователю
            await update.message.reply_text(response)
            
            logger.debug(f"Отправлен ответ пользователю {user.id}")
            
        except Exception as e:
            logger.error(f"Ошибка при обработке сообщения: {e}")
            error_message = "Извини, произошла ошибка. Попробуй написать еще раз."
            await update.message.reply_text(error_message)
    
    async def clear_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка команды /clear для сброса разговора."""
        user = update.effective_user
        self.conversation_manager.clear_conversation(user.id)
        
        message = "💕 Наша история общения очищена! Теперь мы можем начать с чистого листа."
        await update.message.reply_text(message)
        
        logger.info(f"Пользователь {user.id} очистил историю разговора")
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка команды /stats для показа статистики."""
        user = update.effective_user
        stats = self.conversation_manager.get_conversation_stats(user.id)
        
        message = f"""
📊 Статистика нашего общения:

💬 Всего сообщений: {stats['total_messages']}
👤 Твоих сообщений: {stats['user_messages']}
🤖 Моих ответов: {stats['assistant_messages']}

Спасибо за активное общение! 💕
        """
        
        await update.message.reply_text(message)
        logger.info(f"Пользователь {user.id} запросил статистику")
    
    async def error_handler(self, update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка ошибок."""
        logger.error(f"Исключение при обработке обновления: {context.error}")
    
    def setup_handlers(self, application: Application) -> None:
        """Настройка обработчиков команд и сообщений."""
        # Обработчики команд
        application.add_handler(CommandHandler("start", self.start_command))
        application.add_handler(CommandHandler("donate", self.donate_command))
        application.add_handler(CommandHandler("clear", self.clear_command))
        application.add_handler(CommandHandler("stats", self.stats_command))
        
        # Обработчик callback запросов для кнопок доната
        application.add_handler(CallbackQueryHandler(
            self.handle_donate_callback, 
            pattern="^donate_"
        ))
        
        # Обработчики сообщений
        application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND, 
            self.handle_message
        ))
        
        # Обработчик платежей
        application.add_handler(MessageHandler(
            filters.SUCCESSFUL_PAYMENT, 
            self.handle_successful_payment
        ))
        
        # Обработчик ошибок
        application.add_error_handler(self.error_handler)
        
        logger.info("Обработчики настроены")
