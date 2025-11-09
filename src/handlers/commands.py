"""
Обработчики команд бота
"""
import logging
from telebot import TeleBot
from ..database.database import DatabaseManager
from ..ui import messages, keyboards

logger = logging.getLogger(__name__)


def register_command_handlers(bot: TeleBot, db: DatabaseManager, user_states: dict):
    """Регистрирует обработчики команд"""
    
    @bot.message_handler(commands=['start'])
    def start_command(message):
        """Обработчик команды /start"""
        try:
            user_id = message.from_user.id
            username = message.from_user.username
            first_name = message.from_user.first_name
            last_name = message.from_user.last_name
            
            # Добавляем пользователя в базу
            db.add_user(user_id, username, first_name, last_name)
            
            welcome_text = messages.get_welcome_message(first_name)
            bot.send_message(message.chat.id, welcome_text, reply_markup=keyboards.get_main_menu())
            
            logger.info(f"Новый пользователь: {user_id} ({first_name})")
            
        except Exception as e:
            logger.error(f"Ошибка в start_command: {e}")
            bot.send_message(message.chat.id, "❌ Произошла ошибка при запуске бота")
    
    @bot.message_handler(commands=['menu'])
    def menu_command(message):
        """Показывает главное меню"""
        bot.send_message(message.chat.id, messages.get_main_menu_text(), 
                        reply_markup=keyboards.get_main_menu())
    
    @bot.message_handler(commands=['newtrip'])
    def newtrip_command(message):
        """Команда создания нового путешествия"""
        try:
            user_id = message.from_user.id
            user_states[user_id] = {'action': 'new_trip', 'step': 'home_country'}
            bot.send_message(message.chat.id, messages.get_enter_home_country_message())
        except Exception as e:
            logger.error(f"Ошибка в newtrip_command: {e}")
            bot.send_message(message.chat.id, "❌ Ошибка создания путешествия")
    
    @bot.message_handler(commands=['switch'])
    def switch_command(message):
        """Команда переключения путешествий"""
        try:
            user_id = message.from_user.id
            trips = db.get_user_trips(user_id)
            
            if not trips:
                bot.send_message(message.chat.id, messages.get_no_trips_message(),
                               reply_markup=keyboards.get_main_menu())
                return
            
            text = messages.get_trips_list_header()
            for trip in trips:
                trip_id, name, home_country, dest_country, home_cur, dest_cur, rate, balance_home, balance_dest, is_active = trip
                text += messages.get_trip_item(name, home_country, dest_country, home_cur, 
                                              dest_cur, balance_home, balance_dest, is_active)
            
            bot.send_message(message.chat.id, text, reply_markup=keyboards.get_trips_keyboard(trips))
            
        except Exception as e:
            logger.error(f"Ошибка в switch_command: {e}")
            bot.send_message(message.chat.id, "❌ Ошибка получения путешествий")
    
    @bot.message_handler(commands=['balance'])
    def balance_command(message):
        """Команда показа баланса"""
        try:
            user_id = message.from_user.id
            active_trip = db.get_active_trip(user_id)
            
            if not active_trip:
                bot.send_message(message.chat.id, messages.get_no_active_trip_message(),
                               reply_markup=keyboards.get_main_menu())
                return
            
            trip_id, name, home_country, dest_country, home_cur, dest_cur, rate, balance_home, balance_dest = active_trip
            
            text = messages.get_balance_message(name, home_country, dest_country, home_cur, 
                                               dest_cur, balance_home, balance_dest, rate)
            bot.send_message(message.chat.id, text, reply_markup=keyboards.get_back_to_menu_button())
            
        except Exception as e:
            logger.error(f"Ошибка в balance_command: {e}")
            bot.send_message(message.chat.id, "❌ Ошибка получения баланса")
    
    @bot.message_handler(commands=['history'])
    def history_command(message):
        """Команда показа истории"""
        try:
            user_id = message.from_user.id
            active_trip = db.get_active_trip(user_id)
            
            if not active_trip:
                bot.send_message(message.chat.id, messages.get_no_active_trip_message(),
                               reply_markup=keyboards.get_main_menu())
                return
            
            trip_id = active_trip[0]
            expenses = db.get_trip_expenses(trip_id, 10)
            
            if not expenses:
                text = messages.get_history_empty_message()
            else:
                text = messages.get_history_header()
                dest_cur = active_trip[5]
                home_cur = active_trip[4]
                
                for expense in expenses:
                    amount_dest, amount_home, description, created_at = expense
                    text += messages.get_expense_item(amount_dest, amount_home, dest_cur, 
                                                     home_cur, description, created_at)
            
            bot.send_message(message.chat.id, text, reply_markup=keyboards.get_back_to_menu_button())
            
        except Exception as e:
            logger.error(f"Ошибка в history_command: {e}")
            bot.send_message(message.chat.id, "❌ Ошибка получения истории")
    
    @bot.message_handler(commands=['setrate'])
    def setrate_command(message):
        """Команда изменения курса"""
        try:
            user_id = message.from_user.id
            active_trip = db.get_active_trip(user_id)
            
            if not active_trip:
                bot.send_message(message.chat.id, messages.get_no_active_trip_message(),
                               reply_markup=keyboards.get_main_menu())
                return
            
            trip_id, name, home_country, dest_country, home_cur, dest_cur, current_rate, _, _ = active_trip
            
            user_states[user_id] = {
                'action': 'change_rate',
                'trip_id': trip_id,
                'home_currency': home_cur,
                'dest_currency': dest_cur,
                'trip_name': name
            }
            
            text = messages.get_change_rate_menu_message(name, home_country, dest_country, 
                                                        home_cur, dest_cur, current_rate)
            bot.send_message(message.chat.id, text, reply_markup=keyboards.get_change_rate_menu_keyboard())
            
        except Exception as e:
            logger.error(f"Ошибка в setrate_command: {e}")
            bot.send_message(message.chat.id, "❌ Ошибка изменения курса")

