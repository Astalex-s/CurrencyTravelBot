"""
Inline клавиатуры бота
"""
from telebot import types


def get_main_menu() -> types.InlineKeyboardMarkup:
    """Главное меню"""
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        types.InlineKeyboardButton("🆕 Создать путешествие", callback_data="new_trip"),
        types.InlineKeyboardButton("🎒 Мои путешествия", callback_data="my_trips")
    )
    keyboard.add(
        types.InlineKeyboardButton("💰 Баланс", callback_data="balance"),
        types.InlineKeyboardButton("📊 История расходов", callback_data="history")
    )
    keyboard.add(
        types.InlineKeyboardButton("💱 Изменить курс", callback_data="change_rate")
    )
    return keyboard


def get_back_to_menu_button() -> types.InlineKeyboardMarkup:
    """Кнопка возврата в меню"""
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton("◀️ Главное меню", callback_data="main_menu"))
    return keyboard


def get_back_button() -> types.InlineKeyboardMarkup:
    """Кнопка назад"""
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton("◀️ Назад в меню", callback_data="main_menu"))
    return keyboard


def get_trips_keyboard(trips: list) -> types.InlineKeyboardMarkup:
    """Клавиатура со списком путешествий"""
    keyboard = types.InlineKeyboardMarkup()
    
    for trip in trips:
        trip_id = trip[0]
        trip_name = trip[1]
        is_active = trip[9]
        
        button_text = f"{'✅ ' if is_active else ''}{trip_name}"
        keyboard.add(types.InlineKeyboardButton(button_text, callback_data=f"select_trip_{trip_id}"))
    
    keyboard.add(types.InlineKeyboardButton("◀️ Назад в меню", callback_data="main_menu"))
    return keyboard


def get_expense_confirmation_keyboard(amount: float) -> types.InlineKeyboardMarkup:
    """Клавиатура подтверждения расхода"""
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(
        types.InlineKeyboardButton("✅ Да", callback_data=f"confirm_expense_{amount}"),
        types.InlineKeyboardButton("❌ Нет", callback_data="cancel_expense")
    )
    return keyboard


def get_rate_acceptance_keyboard() -> types.InlineKeyboardMarkup:
    """Клавиатура принятия курса"""
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(
        types.InlineKeyboardButton("✅ Да", callback_data="accept_rate"),
        types.InlineKeyboardButton("❌ Нет", callback_data="manual_rate")
    )
    return keyboard


def get_change_rate_menu_keyboard() -> types.InlineKeyboardMarkup:
    """Меню изменения курса"""
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(
        types.InlineKeyboardButton("🌐 Получить текущий курс", callback_data="get_current_rate")
    )
    keyboard.add(
        types.InlineKeyboardButton("✏️ Ввести курс вручную", callback_data="manual_rate_change")
    )
    keyboard.add(
        types.InlineKeyboardButton("◀️ Назад в меню", callback_data="main_menu")
    )
    return keyboard


def get_rate_application_keyboard(current_rate: float) -> types.InlineKeyboardMarkup:
    """Клавиатура применения курса"""
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(
        types.InlineKeyboardButton("✅ Применить этот курс", callback_data=f"apply_rate_{current_rate}"),
        types.InlineKeyboardButton("❌ Отмена", callback_data="change_rate")
    )
    return keyboard


def get_rate_error_keyboard() -> types.InlineKeyboardMarkup:
    """Клавиатура при ошибке получения курса"""
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(
        types.InlineKeyboardButton("✏️ Ввести курс вручную", callback_data="manual_rate_change"),
        types.InlineKeyboardButton("🔄 Попробовать снова", callback_data="get_current_rate")
    )
    keyboard.add(
        types.InlineKeyboardButton("◀️ Назад", callback_data="change_rate")
    )
    return keyboard

