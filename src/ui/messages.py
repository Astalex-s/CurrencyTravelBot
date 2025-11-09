"""
Текстовые сообщения бота
"""

def get_welcome_message(first_name: str) -> str:
    """Приветственное сообщение"""
    return f"""
🌍 Добро пожаловать в мини-кошелёк путешественника!

Привет, {first_name}! Я помогу тебе вести учёт расходов в путешествиях и конвертировать валюты.

🔸 Создавай путешествия с нужными валютными парами
🔸 Веди учёт расходов в местной валюте
🔸 Отслеживай баланс в обеих валютах
🔸 Просматривай историю трат

Выбери действие из меню ниже:
    """

def get_no_active_trip_message() -> str:
    """Сообщение об отсутствии активного путешествия"""
    return "❌ У вас нет активного путешествия.\n\nСоздайте новое путешествие!"

def get_no_trips_message() -> str:
    """Сообщение об отсутствии путешествий"""
    return "📋 У вас пока нет путешествий.\n\nСоздайте новое путешествие!"

def get_balance_message(trip_name: str, home_country: str, dest_country: str,
                        home_cur: str, dest_cur: str, balance_home: float,
                        balance_dest: float, rate: float) -> str:
    """Сообщение с балансом"""
    return f"""💰 Текущий баланс

🎒 {trip_name}
🏠 {home_country} → 🌍 {dest_country}

💵 {format_amount(balance_dest, dest_cur)}
🏠 {format_amount(balance_home, home_cur)}

💱 Курс: 1 {home_cur} = {rate} {dest_cur}"""

def get_trips_list_header() -> str:
    """Заголовок списка путешествий"""
    return "🎒 Ваши путешествия:\n\n"

def get_trip_item(trip_name: str, home_country: str, dest_country: str,
                  home_cur: str, dest_cur: str, balance_home: float,
                  balance_dest: float, is_active: bool) -> str:
    """Элемент списка путешествий"""
    status = "🟢" if is_active else "⚪"
    return f"""{status} {trip_name}
   {home_country} → {dest_country}
   Баланс: {format_amount(balance_dest, dest_cur)} = {format_amount(balance_home, home_cur)}

"""

def get_history_empty_message() -> str:
    """Сообщение о пустой истории"""
    return "📊 История расходов пуста.\n\nНачните тратить деньги! 💸"

def get_history_header() -> str:
    """Заголовок истории расходов"""
    return "📊 История расходов (последние 10):\n\n"

def get_expense_item(amount_dest: float, amount_home: float,
                    dest_cur: str, home_cur: str,
                    description: str, created_at: str) -> str:
    """Элемент истории расходов"""
    text = f"""💸 -{format_amount(amount_dest, dest_cur)}
   = -{format_amount(amount_home, home_cur)}
"""
    if description:
        text += f"   📝 {description}\n"
    text += f"   🕐 {created_at[:16]}\n\n"
    return text

def get_expense_confirmation_message(amount: float, amount_home: float,
                                    dest_cur: str, home_cur: str) -> str:
    """Сообщение для подтверждения расхода"""
    return f"""💸 {format_amount(amount, dest_cur)} = {format_amount(amount_home, home_cur)}

Учесть как расход?"""

def get_expense_recorded_message(amount: float, amount_home: float,
                                dest_cur: str, home_cur: str,
                                new_balance_dest: float, new_balance_home: float) -> str:
    """Сообщение о записанном расходе"""
    return f"""✅ Расход учтён!

💸 Потрачено: {format_amount(amount, dest_cur)} = {format_amount(amount_home, home_cur)}

💰 Остаток:
   {format_amount(new_balance_dest, dest_cur)}
   {format_amount(new_balance_home, home_cur)}"""

def get_insufficient_funds_message(amount: float, dest_cur: str, balance: float) -> str:
    """Сообщение о недостаточности средств"""
    return f"""❌ Недостаточно средств!

Пытаетесь потратить: {format_amount(amount, dest_cur)}
Доступно: {format_amount(balance, dest_cur)}"""

def get_change_rate_menu_message(trip_name: str, home_country: str,
                                dest_country: str, home_cur: str,
                                dest_cur: str, current_rate: float) -> str:
    """Меню изменения курса"""
    return f"""💱 Изменение курса для путешествия '{trip_name}'

🏠 {home_country} ({home_cur}) → 🌍 {dest_country} ({dest_cur})
Текущий курс: 1 {home_cur} = {current_rate} {dest_cur}

Выберите способ установки курса:"""

def get_rate_updated_message(trip_name: str, home_cur: str, dest_cur: str, new_rate: float, 
                            balance_home: float = None, balance_dest: float = None) -> str:
    """Сообщение об обновлении курса"""
    text = f"""✅ Курс обновлён для '{trip_name}'!

💱 Новый курс: 1 {home_cur} = {new_rate:.4f} {dest_cur}"""
    
    if balance_home is not None and balance_dest is not None:
        text += f"""

💰 Обновлённый баланс:
   {format_amount(balance_dest, dest_cur)}
   {format_amount(balance_home, home_cur)}"""
    
    return text

def get_fetching_rate_message(home_cur: str, dest_cur: str) -> str:
    """Сообщение о получении курса"""
    return f"🔄 Получение актуального курса {home_cur} → {dest_cur}..."

def get_current_rate_message(trip_name: str, home_cur: str, dest_cur: str, rate: float) -> str:
    """Сообщение с текущим курсом API"""
    return f"""💱 Актуальный курс для '{trip_name}'

🌐 Текущий курс API:
1 {home_cur} = {rate:.4f} {dest_cur}

Применить этот курс?"""

def get_rate_fetch_error_message() -> str:
    """Сообщение об ошибке получения курса"""
    return """❌ Не удалось получить актуальный курс

Возможные причины:
• Проблемы с интернетом
• Ошибка API exchangerate.host
• Недоступная валютная пара

Выберите альтернативный способ:"""

def get_manual_rate_input_message(trip_name: str, home_cur: str, dest_cur: str) -> str:
    """Сообщение для ручного ввода курса"""
    return f"""💱 Ввод курса вручную для '{trip_name}'

Введите курс: сколько {dest_cur} за 1 {home_cur}?

Примеры:
• 0.85 (если 1 RUB = 0.85 CNY)
• 15.50 (если 1 USD = 15.50 RUB)"""

def get_invalid_rate_message() -> str:
    """Сообщение о неверном формате курса"""
    return "❌ Неверный формат курса. Введите положительное число (например: 0.85 или 15.50):"

# Сообщения для создания путешествия
def get_enter_home_country_message() -> str:
    """Запрос страны отправления"""
    return "🏠 Введите страну отправления (например: Россия, США, Германия):"

def get_unknown_currency_message(country: str) -> str:
    """Сообщение о неизвестной валюте"""
    return f"❌ Не могу определить валюту для '{country}'.\n\nПопробуйте ввести страну по-другому или напишите код валюты (например: RUB, USD, EUR):"

def get_home_country_confirmed_message(country: str, currency: str) -> str:
    """Подтверждение страны отправления"""
    return f"✅ Страна отправления: {country} ({currency})\n\n🌍 Теперь введите страну назначения:"

def get_rate_question_message(country: str, currency: str, home_cur: str, dest_cur: str, rate: float) -> str:
    """Вопрос о курсе"""
    return f"""✅ Страна назначения: {country} ({currency})

💱 Текущий курс: 1 {home_cur} = {rate:.4f} {dest_cur}

Подходит ли этот курс?"""

def get_enter_manual_rate_message(home_cur: str, dest_cur: str) -> str:
    """Запрос ручного ввода курса"""
    return f"❌ Не удалось получить текущий курс.\n\nВведите курс вручную (сколько {dest_cur} за 1 {home_cur}):"

def get_manual_rate_set_message(home_cur: str, dest_cur: str, rate: float) -> str:
    """Подтверждение установки курса"""
    return f"✅ Курс установлен: 1 {home_cur} = {rate} {dest_cur}\n\n💰 Введите начальную сумму в {home_cur}:"

def get_initial_amount_message(home_cur: str, dest_cur: str, amount: float, dest_amount: float) -> str:
    """Подтверждение начальной суммы"""
    return f"""✅ Начальная сумма: {format_amount(amount, home_cur)}
   = {format_amount(dest_amount, dest_cur)}

📝 Введите название путешествия (например: 'Отпуск в Таиланде'):"""

def get_trip_created_message(trip_name: str, home_country: str, dest_country: str,
                            home_cur: str, dest_cur: str, rate: float,
                            initial_amount: float, dest_amount: float) -> str:
    """Сообщение о создании путешествия"""
    return f"""🎉 Путешествие '{trip_name}' создано!

🏠 {home_country} → 🌍 {dest_country}
💱 Курс: 1 {home_cur} = {rate} {dest_cur}
💰 Стартовый баланс:
   {format_amount(dest_amount, dest_cur)}
   {format_amount(initial_amount, home_cur)}

Теперь просто отправляйте сумму расходов числом, и я буду вести учёт!"""

def get_invalid_amount_message() -> str:
    """Сообщение о неверной сумме"""
    return "❌ Неверный формат суммы. Введите число (например: 1000 или 1500.50):"

def get_main_menu_text() -> str:
    """Текст главного меню"""
    return "📋 Главное меню:"

def get_expense_cancelled_message() -> str:
    """Сообщение об отмене расхода"""
    return "❌ Расход отменён."

def format_amount(amount: float, currency: str) -> str:
    """Форматирует сумму с валютой"""
    return f"{amount:,.2f} {currency}".replace(",", " ")

