"""
Обработчики событий бота
"""
from .commands import register_command_handlers
from .callbacks import register_callback_handlers
from .messages import register_message_handlers

def register_all_handlers(bot, db, user_states):
    """Регистрирует все обработчики бота"""
    register_command_handlers(bot, db, user_states)
    register_callback_handlers(bot, db, user_states)
    register_message_handlers(bot, db, user_states)

