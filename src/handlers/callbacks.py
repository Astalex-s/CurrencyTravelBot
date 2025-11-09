"""
Обработчики callback запросов (inline кнопок)
"""
import logging
from telebot import TeleBot
from ..database.database import DatabaseManager
from ..ui import messages, keyboards
from ..api import api_service

logger = logging.getLogger(__name__)


def register_callback_handlers(bot: TeleBot, db: DatabaseManager, user_states: dict):
    """Регистрирует обработчики callback запросов"""
    
    @bot.callback_query_handler(func=lambda call: call.data == "main_menu")
    def main_menu_callback(call):
        """Возвращает в главное меню"""
        bot.edit_message_text(
            messages.get_main_menu_text(),
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboards.get_main_menu()
        )
    
    @bot.callback_query_handler(func=lambda call: call.data == "new_trip")
    def new_trip_callback(call):
        """Обработчик создания нового путешествия"""
        try:
            user_id = call.from_user.id
            user_states[user_id] = {'action': 'new_trip', 'step': 'home_country'}
            
            bot.edit_message_text(
                messages.get_enter_home_country_message(),
                call.message.chat.id,
                call.message.message_id
            )
            
        except Exception as e:
            logger.error(f"Ошибка в new_trip_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка создания путешествия")
    
    @bot.callback_query_handler(func=lambda call: call.data == "my_trips")
    def my_trips_callback(call):
        """Показывает список путешествий пользователя"""
        try:
            user_id = call.from_user.id
            trips = db.get_user_trips(user_id)
            
            if not trips:
                bot.edit_message_text(
                    messages.get_no_trips_message(),
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=keyboards.get_main_menu()
                )
                return
            
            text = messages.get_trips_list_header()
            
            for trip in trips:
                trip_id, name, home_country, dest_country, home_cur, dest_cur, rate, balance_home, balance_dest, is_active = trip
                text += messages.get_trip_item(name, home_country, dest_country, home_cur, 
                                              dest_cur, balance_home, balance_dest, is_active)
            
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, 
                                reply_markup=keyboards.get_trips_keyboard(trips))
            
        except Exception as e:
            logger.error(f"Ошибка в my_trips_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка получения путешествий")
    
    @bot.callback_query_handler(func=lambda call: call.data.startswith("select_trip_"))
    def select_trip_callback(call):
        """Переключение на выбранное путешествие"""
        try:
            trip_id = int(call.data.split("_")[-1])
            user_id = call.from_user.id
            
            db.switch_active_trip(user_id, trip_id)
            
            bot.answer_callback_query(call.id, "✅ Путешествие активировано!")
            my_trips_callback(call)
            
        except Exception as e:
            logger.error(f"Ошибка в select_trip_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка переключения путешествия")
    
    @bot.callback_query_handler(func=lambda call: call.data == "balance")
    def balance_callback(call):
        """Показывает текущий баланс"""
        try:
            user_id = call.from_user.id
            active_trip = db.get_active_trip(user_id)
            
            if not active_trip:
                bot.edit_message_text(
                    messages.get_no_active_trip_message(),
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=keyboards.get_main_menu()
                )
                return
            
            trip_id, name, home_country, dest_country, home_cur, dest_cur, rate, balance_home, balance_dest = active_trip
            
            text = messages.get_balance_message(name, home_country, dest_country, home_cur, 
                                               dest_cur, balance_home, balance_dest, rate)
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, 
                                reply_markup=keyboards.get_back_button())
            
        except Exception as e:
            logger.error(f"Ошибка в balance_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка получения баланса")
    
    @bot.callback_query_handler(func=lambda call: call.data == "history")
    def history_callback(call):
        """Показывает историю расходов"""
        try:
            user_id = call.from_user.id
            active_trip = db.get_active_trip(user_id)
            
            if not active_trip:
                bot.edit_message_text(
                    messages.get_no_active_trip_message(),
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=keyboards.get_main_menu()
                )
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
            
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, 
                                reply_markup=keyboards.get_back_button())
            
        except Exception as e:
            logger.error(f"Ошибка в history_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка получения истории")
    
    @bot.callback_query_handler(func=lambda call: call.data == "change_rate")
    def change_rate_callback(call):
        """Изменение курса валют"""
        try:
            user_id = call.from_user.id
            active_trip = db.get_active_trip(user_id)
            
            if not active_trip:
                bot.edit_message_text(
                    messages.get_no_active_trip_message(),
                    call.message.chat.id,
                    call.message.message_id,
                    reply_markup=keyboards.get_main_menu()
                )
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
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, 
                                reply_markup=keyboards.get_change_rate_menu_keyboard())
            
        except Exception as e:
            logger.error(f"Ошибка в change_rate_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка изменения курса")
    
    @bot.callback_query_handler(func=lambda call: call.data == "get_current_rate")
    def get_current_rate_callback(call):
        """Получить текущий курс через API"""
        try:
            user_id = call.from_user.id
            if user_id not in user_states or user_states[user_id]['action'] != 'change_rate':
                bot.answer_callback_query(call.id, "❌ Ошибка состояния")
                return
            
            state = user_states[user_id]
            home_cur = state['home_currency']
            dest_cur = state['dest_currency']
            trip_name = state['trip_name']
            
            bot.edit_message_text(
                messages.get_fetching_rate_message(home_cur, dest_cur),
                call.message.chat.id,
                call.message.message_id
            )
            
            try:
                current_rate = api_service.get_exchange_rate(home_cur, dest_cur)
                if current_rate:
                    text = messages.get_current_rate_message(trip_name, home_cur, dest_cur, current_rate)
                    keyboard = keyboards.get_rate_application_keyboard(current_rate)
                    bot.edit_message_text(text, call.message.chat.id, call.message.message_id, 
                                        reply_markup=keyboard)
                else:
                    raise Exception("API error")
                    
            except Exception as api_error:
                logger.error(f"Ошибка получения курса через API: {api_error}")
                text = messages.get_rate_fetch_error_message()
                bot.edit_message_text(text, call.message.chat.id, call.message.message_id, 
                                    reply_markup=keyboards.get_rate_error_keyboard())
        
        except Exception as e:
            logger.error(f"Ошибка в get_current_rate_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка получения курса")
    
    @bot.callback_query_handler(func=lambda call: call.data.startswith("apply_rate_"))
    def apply_rate_callback(call):
        """Применить полученный курс"""
        try:
            rate_str = call.data.split("apply_rate_")[1]
            new_rate = float(rate_str)
            
            user_id = call.from_user.id
            if user_id not in user_states or user_states[user_id]['action'] != 'change_rate':
                bot.answer_callback_query(call.id, "❌ Ошибка состояния")
                return
            
            state = user_states[user_id]
            trip_id = state['trip_id']
            trip_name = state['trip_name']
            home_cur = state['home_currency']
            dest_cur = state['dest_currency']
            
            # Обновляем курс (баланс пересчитывается автоматически)
            db.update_exchange_rate(trip_id, new_rate)
            
            # Получаем обновлённый баланс
            updated_trip = db.get_active_trip(user_id)
            if updated_trip:
                balance_home = updated_trip[7]
                balance_dest = updated_trip[8]
                text = messages.get_rate_updated_message(trip_name, home_cur, dest_cur, new_rate, 
                                                        balance_home, balance_dest)
            else:
                text = messages.get_rate_updated_message(trip_name, home_cur, dest_cur, new_rate)
            
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, 
                                reply_markup=keyboards.get_back_to_menu_button())
            bot.answer_callback_query(call.id, "✅ Курс применён!")
            
            del user_states[user_id]
            
        except Exception as e:
            logger.error(f"Ошибка в apply_rate_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка применения курса")
    
    @bot.callback_query_handler(func=lambda call: call.data == "manual_rate_change")
    def manual_rate_change_callback(call):
        """Ввести курс вручную для изменения существующего"""
        try:
            user_id = call.from_user.id
            if user_id not in user_states or user_states[user_id]['action'] != 'change_rate':
                bot.answer_callback_query(call.id, "❌ Ошибка состояния")
                return
            
            state = user_states[user_id]
            user_states[user_id]['step'] = 'manual_rate_input'
            
            home_cur = state['home_currency']
            dest_cur = state['dest_currency']
            trip_name = state['trip_name']
            
            text = messages.get_manual_rate_input_message(trip_name, home_cur, dest_cur)
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
            
        except Exception as e:
            logger.error(f"Ошибка в manual_rate_change_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка")
    
    @bot.callback_query_handler(func=lambda call: call.data == "accept_rate")
    def accept_rate_callback(call):
        """Принять курс от API при создании путешествия"""
        try:
            user_id = call.from_user.id
            if user_id in user_states and 'api_rate' in user_states[user_id]:
                user_states[user_id]['exchange_rate'] = user_states[user_id]['api_rate']
                user_states[user_id]['step'] = 'initial_amount'
                
                state = user_states[user_id]
                text = messages.get_manual_rate_set_message(state['home_currency'], 
                                                           state['destination_currency'], 
                                                           state['exchange_rate'])
                bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
        except Exception as e:
            logger.error(f"Ошибка в accept_rate_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка")
    
    @bot.callback_query_handler(func=lambda call: call.data == "manual_rate")
    def manual_rate_callback(call):
        """Ввести курс вручную для нового путешествия"""
        try:
            user_id = call.from_user.id
            if user_id in user_states:
                user_states[user_id]['step'] = 'manual_rate'
                state = user_states[user_id]
                
                text = messages.get_enter_manual_rate_message(state['home_currency'], 
                                                            state['destination_currency'])
                bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
        except Exception as e:
            logger.error(f"Ошибка в manual_rate_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка")
    
    @bot.callback_query_handler(func=lambda call: call.data.startswith("confirm_expense_"))
    def confirm_expense_callback(call):
        """Подтверждение расхода"""
        try:
            data_parts = call.data.split("_")
            amount = float(data_parts[2])
            
            user_id = call.from_user.id
            active_trip = db.get_active_trip(user_id)
            
            if not active_trip:
                bot.answer_callback_query(call.id, "❌ Нет активного путешествия")
                return
            
            trip_id, name, _, _, home_cur, dest_cur, rate, balance_home, balance_dest = active_trip
            
            amount_home = amount / rate
            db.add_expense(trip_id, amount, amount_home)
            
            new_balance_dest = balance_dest - amount
            new_balance_home = balance_home - amount_home
            
            text = messages.get_expense_recorded_message(amount, amount_home, dest_cur, home_cur, 
                                                        new_balance_dest, new_balance_home)
            bot.edit_message_text(text, call.message.chat.id, call.message.message_id, 
                                reply_markup=keyboards.get_back_to_menu_button())
            bot.answer_callback_query(call.id, "✅ Расход записан!")
            
        except Exception as e:
            logger.error(f"Ошибка в confirm_expense_callback: {e}")
            bot.answer_callback_query(call.id, "❌ Ошибка записи расхода")
    
    @bot.callback_query_handler(func=lambda call: call.data == "cancel_expense")
    def cancel_expense_callback(call):
        """Отмена расхода"""
        bot.edit_message_text(
            messages.get_expense_cancelled_message(),
            call.message.chat.id,
            call.message.message_id,
            reply_markup=keyboards.get_main_menu()
        )
        bot.answer_callback_query(call.id, "Расход отменён")

