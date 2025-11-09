"""
Обработчики текстовых сообщений
"""
import logging
from telebot import TeleBot
from ..database.database import DatabaseManager
from ..ui import messages, keyboards
from ..utils import utils
from ..api import api_service

logger = logging.getLogger(__name__)


def register_message_handlers(bot: TeleBot, db: DatabaseManager, user_states: dict):
    """Регистрирует обработчики текстовых сообщений"""
    
    @bot.message_handler(content_types=['text'])
    def handle_text_message(message):
        """Обработчик текстовых сообщений"""
        try:
            user_id = message.from_user.id
            text = message.text.strip()
            
            # Проверяем состояние пользователя
            if user_id in user_states:
                state = user_states[user_id]
                
                if state['action'] == 'new_trip':
                    handle_new_trip_flow(message, state, bot, db, user_states)
                elif state['action'] == 'change_rate':
                    handle_change_rate_flow(message, state, bot, db, user_states)
                else:
                    del user_states[user_id]
                    handle_amount_message(message, bot, db)
            else:
                # Проверяем, является ли сообщение числом (расход)
                handle_amount_message(message, bot, db)
                
        except Exception as e:
            logger.error(f"Ошибка в handle_text_message: {e}")
            bot.send_message(message.chat.id, "❌ Произошла ошибка при обработке сообщения")


def handle_new_trip_flow(message, state, bot, db, user_states):
    """Обрабатывает процесс создания нового путешествия"""
    try:
        user_id = message.from_user.id
        text = message.text.strip()
        
        if state['step'] == 'home_country':
            home_currency = utils.get_currency_for_country(text)
            if not home_currency:
                bot.send_message(message.chat.id, messages.get_unknown_currency_message(text))
                return
            
            state['home_country'] = text
            state['home_currency'] = home_currency
            state['step'] = 'destination_country'
            
            bot.send_message(message.chat.id, 
                           messages.get_home_country_confirmed_message(text, home_currency))
            
        elif state['step'] == 'destination_country':
            dest_currency = utils.get_currency_for_country(text)
            if not dest_currency:
                bot.send_message(message.chat.id, messages.get_unknown_currency_message(text))
                return
            
            state['destination_country'] = text
            state['destination_currency'] = dest_currency
            
            # Получаем курс от API
            try:
                current_rate = api_service.get_exchange_rate(state['home_currency'], dest_currency)
                if current_rate:
                    state['api_rate'] = current_rate
                    
                    text_msg = messages.get_rate_question_message(
                        text, dest_currency, state['home_currency'], dest_currency, current_rate
                    )
                    bot.send_message(message.chat.id, text_msg, 
                                   reply_markup=keyboards.get_rate_acceptance_keyboard())
                else:
                    raise Exception("API error")
                    
            except Exception as e:
                logger.error(f"Ошибка получения курса: {e}")
                state['step'] = 'manual_rate'
                bot.send_message(message.chat.id, 
                               messages.get_enter_manual_rate_message(state['home_currency'], 
                                                                      dest_currency))
        
        elif state['step'] == 'manual_rate':
            amount = utils.parse_amount(text)
            if not amount or not utils.validate_rate(amount):
                bot.send_message(message.chat.id, messages.get_invalid_rate_message())
                return
            
            state['exchange_rate'] = amount
            state['step'] = 'initial_amount'
            
            bot.send_message(message.chat.id, 
                           messages.get_manual_rate_set_message(state['home_currency'], 
                                                               state['destination_currency'], 
                                                               amount))
        
        elif state['step'] == 'initial_amount':
            amount = utils.parse_amount(text)
            if not amount:
                bot.send_message(message.chat.id, messages.get_invalid_amount_message())
                return
            
            state['initial_amount'] = amount
            state['step'] = 'trip_name'
            
            dest_amount = utils.calculate_conversion(amount, state['exchange_rate'])
            
            bot.send_message(message.chat.id, 
                           messages.get_initial_amount_message(state['home_currency'], 
                                                              state['destination_currency'], 
                                                              amount, dest_amount))
        
        elif state['step'] == 'trip_name':
            trip_name = text
            
            # Создаем путешествие
            trip_id = db.create_trip(
                user_id, trip_name,
                state['home_country'], state['destination_country'],
                state['home_currency'], state['destination_currency'],
                state['exchange_rate'], state['initial_amount']
            )
            
            dest_amount = utils.calculate_conversion(state['initial_amount'], state['exchange_rate'])
            
            bot.send_message(message.chat.id, 
                           messages.get_trip_created_message(
                               trip_name, state['home_country'], state['destination_country'],
                               state['home_currency'], state['destination_currency'],
                               state['exchange_rate'], state['initial_amount'], dest_amount
                           ),
                           reply_markup=keyboards.get_main_menu())
            
            del user_states[user_id]
            
    except Exception as e:
        logger.error(f"Ошибка в handle_new_trip_flow: {e}")
        bot.send_message(message.chat.id, "❌ Ошибка создания путешествия")
        if user_id in user_states:
            del user_states[user_id]


def handle_change_rate_flow(message, state, bot, db, user_states):
    """Обрабатывает изменение курса валют"""
    try:
        user_id = message.from_user.id
        text = message.text.strip()
        
        if state.get('step') == 'manual_rate_input':
            amount = utils.parse_amount(text)
            if not amount or not utils.validate_rate(amount):
                bot.send_message(message.chat.id, messages.get_invalid_rate_message())
                return
            
            trip_id = state['trip_id']
            trip_name = state['trip_name']
            home_cur = state['home_currency']
            dest_cur = state['dest_currency']
            
            # Обновляем курс (баланс пересчитывается автоматически)
            db.update_exchange_rate(trip_id, amount)
            
            # Получаем обновлённый баланс
            user_id = message.from_user.id
            updated_trip = db.get_active_trip(user_id)
            if updated_trip:
                balance_home = updated_trip[7]
                balance_dest = updated_trip[8]
                text_response = messages.get_rate_updated_message(trip_name, home_cur, dest_cur, amount, 
                                                                  balance_home, balance_dest)
            else:
                text_response = messages.get_rate_updated_message(trip_name, home_cur, dest_cur, amount)
            
            bot.send_message(message.chat.id, text_response, reply_markup=keyboards.get_main_menu())
            
            del user_states[user_id]
        else:
            # Старая логика для обратной совместимости
            amount = utils.parse_amount(text)
            if not amount or not utils.validate_rate(amount):
                bot.send_message(message.chat.id, messages.get_invalid_rate_message())
                return
            
            trip_id = state['trip_id']
            # Обновляем курс (баланс пересчитывается автоматически)
            db.update_exchange_rate(trip_id, amount)
            
            # Получаем обновлённый баланс
            user_id = message.from_user.id
            updated_trip = db.get_active_trip(user_id)
            if updated_trip:
                balance_home = updated_trip[7]
                balance_dest = updated_trip[8]
                home_cur = updated_trip[4]
                dest_cur = updated_trip[5]
                bot.send_message(message.chat.id, 
                               f"✅ Курс обновлён!\n\nНовый курс: {amount}\n\n"
                               f"💰 Обновлённый баланс:\n"
                               f"   {messages.format_amount(balance_dest, dest_cur)}\n"
                               f"   {messages.format_amount(balance_home, home_cur)}",
                               reply_markup=keyboards.get_main_menu())
            else:
                bot.send_message(message.chat.id, 
                               f"✅ Курс обновлён!\n\nНовый курс: {amount}",
                               reply_markup=keyboards.get_main_menu())
            
            del user_states[user_id]
            
    except Exception as e:
        logger.error(f"Ошибка в handle_change_rate_flow: {e}")
        bot.send_message(message.chat.id, "❌ Ошибка изменения курса")
        if user_id in user_states:
            del user_states[user_id]


def handle_amount_message(message, bot, db):
    """Обрабатывает сообщения с суммами расходов"""
    try:
        user_id = message.from_user.id
        text = message.text.strip()
        
        amount = utils.parse_amount(text)
        if not amount:
            # Если это не число, показываем главное меню
            bot.send_message(message.chat.id, messages.get_main_menu_text(), 
                           reply_markup=keyboards.get_main_menu())
            return
        
        # Получаем активное путешествие
        active_trip = db.get_active_trip(user_id)
        
        if not active_trip:
            bot.send_message(message.chat.id, messages.get_no_active_trip_message(), 
                           reply_markup=keyboards.get_main_menu())
            return
        
        trip_id, name, home_country, dest_country, home_cur, dest_cur, rate, balance_home, balance_dest = active_trip
        
        # Рассчитываем сумму в домашней валюте
        amount_home = utils.calculate_reverse_conversion(amount, rate)
        
        # Проверяем, достаточно ли средств
        if amount > balance_dest:
            bot.send_message(message.chat.id, 
                           messages.get_insufficient_funds_message(amount, dest_cur, balance_dest))
            return
        
        # Создаем клавиатуру для подтверждения
        text_response = messages.get_expense_confirmation_message(amount, amount_home, dest_cur, home_cur)
        bot.send_message(message.chat.id, text_response, 
                       reply_markup=keyboards.get_expense_confirmation_keyboard(amount))
        
    except Exception as e:
        logger.error(f"Ошибка в handle_amount_message: {e}")
        bot.send_message(message.chat.id, "❌ Ошибка обработки суммы")

