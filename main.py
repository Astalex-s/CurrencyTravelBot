"""
Главный файл запуска Telegram-бота Travel Wallet
"""
import logging
import sys
import os
import telebot

# Добавляем корневую директорию проекта в путь для импорта
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from src.core.config import TELEGRAM_BOT_TOKEN, LOG_FILE, LOG_LEVEL, DATABASE_NAME
from src.database.database import DatabaseManager
from src.handlers import register_all_handlers

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def main():
    """Основная функция запуска бота"""
    
    # Проверка токена
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN не найден в переменных окружения")
        logger.error("Создайте файл .env и добавьте туда TELEGRAM_BOT_TOKEN")
        return
    
    # Инициализация бота и базы данных
    try:
        logger.info("Инициализация бота...")
        bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)
        
        logger.info(f"Инициализация базы данных: {DATABASE_NAME}")
        db = DatabaseManager(DATABASE_NAME)
        
        # Словарь для временного хранения состояний пользователей
        user_states = {}
        
        # Регистрация обработчиков
        logger.info("Регистрация обработчиков...")
        register_all_handlers(bot, db, user_states)
        
        logger.info("=" * 50)
        logger.info("🚀 Travel Wallet Bot успешно запущен!")
        logger.info("=" * 50)
        
        # Запуск бота
        bot.infinity_polling(none_stop=True, timeout=60, long_polling_timeout=60)
        
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка бота: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()

