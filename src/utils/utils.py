"""
Вспомогательные функции
"""
from typing import Optional
from ..core.config import COUNTRY_CURRENCIES


def get_currency_for_country(country: str) -> Optional[str]:
    """
    Получает код валюты для страны
    
    Args:
        country: Название страны
    
    Returns:
        Код валюты или None
    """
    country_lower = country.lower().strip()
    return COUNTRY_CURRENCIES.get(country_lower)


def format_amount(amount: float, currency: str) -> str:
    """
    Форматирует сумму с валютой
    
    Args:
        amount: Сумма
        currency: Код валюты
    
    Returns:
        Отформатированная строка
    """
    return f"{amount:,.2f} {currency}".replace(",", " ")


def parse_amount(text: str) -> Optional[float]:
    """
    Парсит сумму из текста
    
    Args:
        text: Текст с суммой
    
    Returns:
        Число или None если не удалось распарсить
    """
    try:
        amount = float(text.replace(',', '.'))
        if amount > 0:
            return amount
        return None
    except ValueError:
        return None


def validate_rate(rate: float) -> bool:
    """
    Валидирует курс обмена
    
    Args:
        rate: Курс обмена
    
    Returns:
        True если курс валиден
    """
    return rate > 0 and rate < 1000000  # Разумные пределы


def calculate_conversion(amount: float, rate: float) -> float:
    """
    Рассчитывает конвертацию валюты
    
    Args:
        amount: Исходная сумма
        rate: Курс обмена
    
    Returns:
        Конвертированная сумма
    """
    return amount * rate


def calculate_reverse_conversion(amount: float, rate: float) -> float:
    """
    Рассчитывает обратную конвертацию валюты
    
    Args:
        amount: Сумма в целевой валюте
        rate: Курс обмена (прямой)
    
    Returns:
        Сумма в исходной валюте
    """
    return amount / rate if rate > 0 else 0

