# Telegram Romantic Chatbot

A sophisticated Telegram chatbot that engages in romantic and erotic conversations using a local large language model (LLM). The bot maintains conversation context, has a configurable romantic personality, and includes a donation system.

## Features

- **Local LLM Integration**: Uses HuggingFace Transformers with 8-bit quantization for efficient GPU memory usage
- **Context Management**: Maintains conversation history per user with automatic trimming
- **Configurable Personality**: Romantic companion persona with customizable traits
- **Payment Integration**: Telegram Payments API for donations
- **Error Handling**: Comprehensive error handling and logging
- **Russian Language**: Optimized for Russian conversations

## Requirements

- Python 3.8+
- RTX 5080 GPU with 16GB VRAM (or similar)
- CUDA-compatible PyTorch installation
- Telegram Bot Token
- Telegram Payment Provider Token

## Installation

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   - Copy `env_example.txt` to `.env`
   - Fill in your Telegram bot token and payment provider token:
   ```
   TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
   TELEGRAM_PROVIDER_TOKEN=your_telegram_payment_provider_token_here
   ```

4. **Get Telegram Bot Token**:
   - Message [@BotFather](https://t.me/botfather) on Telegram
   - Create a new bot with `/newbot`
   - Copy the token to your `.env` file

5. **Set up Payment Provider** (optional):
   - Contact [@BotFather](https://t.me/botfather) for payment setup
   - Get your provider token and add it to `.env`

## 📁 Project Structure

```
chatbot/
├── main.py                    # Главная точка входа
├── requirements.txt           # Python зависимости
├── config.py                 # Настройки конфигурации
├── env_example.txt           # Шаблон переменных окружения
├── README.md                 # Документация
└── src/                      # Исходный код
    ├── __init__.py
    ├── llm/                  # Модуль для работы с LLM
    │   ├── __init__.py
    │   └── local_llm.py
    ├── conversation/         # Управление разговорами
    │   ├── __init__.py
    │   └── conversation_manager.py
    ├── persona/              # Управление личностью бота
    │   ├── __init__.py
    │   └── persona_manager.py
    ├── telegram/             # Telegram Bot API
    │   ├── __init__.py
    │   ├── telegram_bot.py
    │   └── handlers.py
    └── utils/                # Вспомогательные утилиты
        ├── __init__.py
        ├── logger.py
        └── validators.py
```

## Usage

1. **Run the bot**:
   ```bash
   python main.py
   ```

2. **Start a conversation**:
   - Find your bot on Telegram
   - Send `/start` to begin
   - The bot will load the LLM model on first run (may take a few minutes)

## Commands

- `/start` - Initialize conversation with the bot
- `/donate` - Show donation options
- `/clear` - Clear conversation history
- `/stats` - Show conversation statistics

## Model Configuration

The bot uses `ai-forever/rugpt3large_based_on_gpt2` by default, optimized for Russian text generation. You can modify the model in the `config.py` file:

```python
DEFAULT_MODEL_NAME = "your-preferred-model"
```

### Recommended Models for Russian:
- `ai-forever/rugpt3large_based_on_gpt2` (default)
- `ai-forever/rugpt3medium_based_on_gpt2`
- `DeepPavlov/rugpt3large_based_on_gpt2`

## Personality Customization

The bot's personality is defined in the `PersonaManager` class (`src/persona/persona_manager.py`). You can modify:

- Name and age
- Personality traits
- System prompt
- Response style

Example customization:
```python
custom_persona = {
    "name": "YourBotName",
    "age": "25",
    "personality": "your personality description",
    "system_prompt": "Your custom system prompt..."
}
persona_manager = PersonaManager(custom_persona)
```

## Memory Management

- Conversation history is limited to 20 messages per user by default
- History is automatically trimmed to fit within model token limits
- Each user's conversation is stored separately
- Use `/clear` command to reset conversation history

## Payment Integration

The bot includes a donation system using Telegram's Payments API:

- Users can donate via `/donate` command
- Two donation amounts: 100₽ and 500₽
- Automatic thank-you messages after successful payment
- Payment provider token required for functionality

## Error Handling

The bot includes comprehensive error handling for:
- Model loading failures
- Text generation errors
- Telegram API errors
- Payment processing issues
- Network connectivity problems

## Performance Optimization

- 8-bit quantization for GPU memory efficiency
- Automatic device mapping (CUDA/CPU)
- Conversation history trimming
- Efficient tokenization and generation

## Troubleshooting

### Common Issues:

1. **CUDA out of memory**:
   - Reduce `max_new_tokens` in the pipeline
   - Use 4-bit quantization instead of 8-bit
   - Close other GPU-intensive applications

2. **Model loading fails**:
   - Check internet connection
   - Verify model name is correct
   - Ensure sufficient disk space

3. **Telegram API errors**:
   - Verify bot token is correct
   - Check bot permissions
   - Ensure webhook is not set (for polling mode)

### Logs:
The bot provides detailed logging. Check console output for error messages and debugging information.

## Security Notes

- Never commit your `.env` file with real tokens
- Use environment variables for sensitive data
- Regularly rotate your bot tokens
- Monitor bot usage and implement rate limiting if needed

## Legal Considerations

- Ensure compliance with Telegram's Terms of Service
- Respect content policies and guidelines
- Consider age verification for adult content
- Implement appropriate content filtering

## Contributing

Feel free to submit issues and enhancement requests. When contributing:

1. Follow the existing code style
2. Add appropriate error handling
3. Update documentation as needed
4. Test thoroughly before submitting

## License

This project is for educational and personal use. Please ensure compliance with all applicable laws and platform terms of service.
