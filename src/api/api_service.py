"""
Сервис для работы с API exchangerate.host
"""
import logging
import requests
from typing import Optional, Dict, Any
from ..core.config import CURRENCY_ACCESS_KEY

logger = logging.getLogger(__name__)

# Базовый URL API
BASE_URL = "http://api.exchangerate.host"


def convert_currency(amount: float, from_currency: str, to_currency: str) -> Dict[str, Any]:
    """
    Конвертирует валюту через API exchangerate.host
    
    Args:
        amount: Сумма для конвертации
        from_currency: Исходная валюта (код)
        to_currency: Целевая валюта (код)
    
    Returns:
        Словарь с результатом конвертации
    """
    try:
        url = f"{BASE_URL}/convert"
        params = {
            "access_key": CURRENCY_ACCESS_KEY,
            "from": from_currency,
            "to": to_currency,
            "amount": amount,
        }
        
        logger.info(f"Запрос конвертации: {amount} {from_currency} -> {to_currency}")
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if data.get('success'):
            logger.info(f"Конвертация успешна: {data.get('result')}")
        else:
            logger.error(f"Ошибка API: {data.get('error', 'Unknown error')}")
        
        return data
        
    except requests.exceptions.Timeout:
        logger.error("Таймаут при запросе к API")
        return {"success": False, "error": {"info": "Request timeout"}}
    except requests.exceptions.RequestException as e:
        logger.error(f"Ошибка запроса к API: {e}")
        return {"success": False, "error": {"info": str(e)}}
    except Exception as e:
        logger.error(f"Неожиданная ошибка при конвертации: {e}")
        return {"success": False, "error": {"info": str(e)}}


def get_exchange_rate(from_currency: str, to_currency: str) -> Optional[float]:
    """
    Получает текущий курс обмена между двумя валютами
    
    Args:
        from_currency: Исходная валюта (код)
        to_currency: Целевая валюта (код)
    
    Returns:
        Курс обмена или None в случае ошибки
    """
    try:
        result = convert_currency(1, from_currency, to_currency)
        
        if result.get('success') and 'result' in result:
            return result['result']
        
        return None
        
    except Exception as e:
        logger.error(f"Ошибка получения курса: {e}")
        return None


def get_current_rates(base_currency: str, target_currencies: list) -> Dict[str, Any]:
    """
    Получает текущие курсы для нескольких валют
    
    Args:
        base_currency: Базовая валюта (код)
        target_currencies: Список целевых валют
    
    Returns:
        Словарь с курсами валют
    """
    try:
        url = f"{BASE_URL}/live"
        params = {
            "access_key": CURRENCY_ACCESS_KEY,
            "currencies": ",".join(target_currencies),
            "source": base_currency,
        }
        
        logger.info(f"Запрос курсов: {base_currency} -> {target_currencies}")
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if data.get('success'):
            logger.info("Курсы получены успешно")
        else:
            logger.error(f"Ошибка API: {data.get('error', 'Unknown error')}")
        
        return data
        
    except requests.exceptions.Timeout:
        logger.error("Таймаут при запросе к API")
        return {"success": False, "error": {"info": "Request timeout"}}
    except requests.exceptions.RequestException as e:
        logger.error(f"Ошибка запроса к API: {e}")
        return {"success": False, "error": {"info": str(e)}}
    except Exception as e:
        logger.error(f"Неожиданная ошибка при получении курсов: {e}")
        return {"success": False, "error": {"info": str(e)}}


def get_all_supported_currencies() -> Dict[str, str]:
    """
    Получает список всех поддерживаемых валют
    
    Returns:
        Словарь валют {код: название}
    """
    try:
        url = f"{BASE_URL}/list"
        params = {
            "access_key": CURRENCY_ACCESS_KEY,
        }
        
        logger.info("Запрос списка поддерживаемых валют")
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if data.get('success'):
            logger.info(f"Получено {len(data.get('currencies', {}))} валют")
            return data.get("currencies", {})
        else:
            logger.error(f"Ошибка API: {data.get('error', 'Unknown error')}")
            return {}
        
    except Exception as e:
        logger.error(f"Ошибка получения списка валют: {e}")
        return {}


def validate_currency_pair(from_currency: str, to_currency: str) -> bool:
    """
    Проверяет доступность валютной пары
    
    Args:
        from_currency: Исходная валюта (код)
        to_currency: Целевая валюта (код)
    
    Returns:
        True если пара доступна, иначе False
    """
    try:
        result = get_exchange_rate(from_currency, to_currency)
        return result is not None
    except Exception as e:
        logger.error(f"Ошибка валидации валютной пары: {e}")
        return False


if __name__ == "__main__":
    # Тестирование модуля
    print("Тест конвертации валют:")
    result = convert_currency(100, "RUB", "EUR")
    print(f"100 RUB = {result.get('result')} EUR")
    
    print("\nТест получения курса:")
    rate = get_exchange_rate("USD", "RUB")
    print(f"1 USD = {rate} RUB")

