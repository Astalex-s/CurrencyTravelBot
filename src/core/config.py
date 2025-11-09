"""
Конфигурация бота и глобальные настройки
"""
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Токены и ключи API
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CURRENCY_ACCESS_KEY = os.getenv("CURRENCY_ACCESS_KEY")

# Настройки базы данных
DATABASE_NAME = "travel_wallet.db"

# Настройки логирования
LOG_FILE = "travel_bot.log"
LOG_LEVEL = "INFO"

# Словарь кодов валют для стран
COUNTRY_CURRENCIES = {
    # Россия и СНГ
    'россия': 'RUB', 'russia': 'RUB',
    'беларусь': 'BYN', 'belarus': 'BYN',
    'казахстан': 'KZT', 'kazakhstan': 'KZT',
    'украина': 'UAH', 'ukraine': 'UAH',
    
    # Америка
    'сша': 'USD', 'usa': 'USD', 'америка': 'USD',
    'канада': 'CAD', 'canada': 'CAD',
    'мексика': 'MXN', 'mexico': 'MXN',
    'бразилия': 'BRL', 'brazil': 'BRL',
    'аргентина': 'ARS', 'argentina': 'ARS',
    
    # Европа
    'германия': 'EUR', 'germany': 'EUR',
    'франция': 'EUR', 'france': 'EUR',
    'италия': 'EUR', 'italy': 'EUR',
    'испания': 'EUR', 'spain': 'EUR',
    'нидерланды': 'EUR', 'netherlands': 'EUR', 'голландия': 'EUR',
    'бельгия': 'EUR', 'belgium': 'EUR',
    'австрия': 'EUR', 'austria': 'EUR',
    'португалия': 'EUR', 'portugal': 'EUR',
    'греция': 'EUR', 'greece': 'EUR',
    'кипр': 'EUR', 'cyprus': 'EUR',
    'мальта': 'EUR', 'malta': 'EUR',
    
    'великобритания': 'GBP', 'uk': 'GBP', 'england': 'GBP', 'англия': 'GBP', 'британия': 'GBP',
    'швейцария': 'CHF', 'switzerland': 'CHF',
    'норвегия': 'NOK', 'norway': 'NOK',
    'швеция': 'SEK', 'sweden': 'SEK',
    'дания': 'DKK', 'denmark': 'DKK',
    'чехия': 'CZK', 'czech republic': 'CZK', 'чешская республика': 'CZK',
    'польша': 'PLN', 'poland': 'PLN',
    'венгрия': 'HUF', 'hungary': 'HUF',
    'румыния': 'RON', 'romania': 'RON',
    'болгария': 'BGN', 'bulgaria': 'BGN',
    'хорватия': 'EUR', 'croatia': 'EUR',
    'сербия': 'RSD', 'serbia': 'RSD',
    'черногория': 'EUR', 'montenegro': 'EUR',
    'албания': 'ALL', 'albania': 'ALL',
    'исландия': 'ISK', 'iceland': 'ISK',
    
    # Азия
    'китай': 'CNY', 'china': 'CNY',
    'япония': 'JPY', 'japan': 'JPY',
    'южная корея': 'KRW', 'korea': 'KRW', 'корея': 'KRW', 'south korea': 'KRW',
    'таиланд': 'THB', 'thailand': 'THB', 'тайланд': 'THB',
    'вьетнам': 'VND', 'vietnam': 'VND',
    'индия': 'INR', 'india': 'INR',
    'индонезия': 'IDR', 'indonesia': 'IDR',
    'малайзия': 'MYR', 'malaysia': 'MYR',
    'сингапур': 'SGD', 'singapore': 'SGD',
    'филиппины': 'PHP', 'philippines': 'PHP',
    'лаос': 'LAK', 'laos': 'LAK',
    'камбоджа': 'KHR', 'cambodia': 'KHR',
    'мьянма': 'MMK', 'myanmar': 'MMK', 'бирма': 'MMK',
    'бангладеш': 'BDT', 'bangladesh': 'BDT',
    'шри ланка': 'LKR', 'sri lanka': 'LKR', 'шри-ланка': 'LKR',
    'непал': 'NPR', 'nepal': 'NPR',
    'мальдивы': 'MVR', 'maldives': 'MVR',
    'монголия': 'MNT', 'mongolia': 'MNT',
    
    # Ближний Восток
    'турция': 'TRY', 'turkey': 'TRY',
    'израиль': 'ILS', 'israel': 'ILS',
    'иордания': 'JOD', 'jordan': 'JOD',
    'ливан': 'LBP', 'lebanon': 'LBP',
    'сирия': 'SYP', 'syria': 'SYP',
    'ирак': 'IQD', 'iraq': 'IQD',
    'иран': 'IRR', 'iran': 'IRR',
    'саудовская аравия': 'SAR', 'saudi arabia': 'SAR',
    'оаэ': 'AED', 'uae': 'AED', 'эмираты': 'AED',
    'катар': 'QAR', 'qatar': 'QAR',
    'кувейт': 'KWD', 'kuwait': 'KWD',
    'бахрейн': 'BHD', 'bahrain': 'BHD',
    'оман': 'OMR', 'oman': 'OMR',
    'йемен': 'YER', 'yemen': 'YER',
    
    # Африка
    'египет': 'EGP', 'egypt': 'EGP',
    'марокко': 'MAD', 'morocco': 'MAD',
    'тунис': 'TND', 'tunisia': 'TND',
    'алжир': 'DZD', 'algeria': 'DZD',
    'ливия': 'LYD', 'libya': 'LYD',
    'судан': 'SDG', 'sudan': 'SDG',
    'эфиопия': 'ETB', 'ethiopia': 'ETB',
    'кения': 'KES', 'kenya': 'KES',
    'танзания': 'TZS', 'tanzania': 'TZS',
    'уганда': 'UGX', 'uganda': 'UGX',
    'руанда': 'RWF', 'rwanda': 'RWF',
    'гана': 'GHS', 'ghana': 'GHS',
    'нигерия': 'NGN', 'nigeria': 'NGN',
    'сенегал': 'XOF', 'senegal': 'XOF',
    'мали': 'XOF', 'mali': 'XOF',
    'буркина фасо': 'XOF', 'burkina faso': 'XOF',
    'кот-д\'ивуар': 'XOF', 'ivory coast': 'XOF',
    'того': 'XOF', 'togo': 'XOF',
    'бенин': 'XOF', 'benin': 'XOF',
    'нигер': 'XOF', 'niger': 'XOF',
    'гвинея-бисау': 'XOF', 'guinea-bissau': 'XOF',
    'камерун': 'XAF', 'cameroon': 'XAF',
    'чад': 'XAF', 'chad': 'XAF',
    'центральноафриканская республика': 'XAF', 'central african republic': 'XAF',
    'конго': 'XAF', 'congo': 'XAF',
    'габон': 'XAF', 'gabon': 'XAF',
    'экваториальная гвинея': 'XAF', 'equatorial guinea': 'XAF',
    'замбия': 'ZMW', 'zambia': 'ZMW',
    'зимбабве': 'ZWL', 'zimbabwe': 'ZWL',
    'ботсвана': 'BWP', 'botswana': 'BWP',
    'намибия': 'NAD', 'namibia': 'NAD',
    'юар': 'ZAR', 'south africa': 'ZAR', 'южная африка': 'ZAR',
    'лесото': 'LSL', 'lesotho': 'LSL',
    'свазиленд': 'SZL', 'swaziland': 'SZL', 'эсватини': 'SZL',
    'мозамбик': 'MZN', 'mozambique': 'MZN',
    'мадагаскар': 'MGA', 'madagascar': 'MGA',
    'маврикий': 'MUR', 'mauritius': 'MUR',
    'сейшелы': 'SCR', 'seychelles': 'SCR',
    
    # Океания
    'австралия': 'AUD', 'australia': 'AUD',
    'новая зеландия': 'NZD', 'new zealand': 'NZD',
    'фиджи': 'FJD', 'fiji': 'FJD',
    'вануату': 'VUV', 'vanuatu': 'VUV',
    'тонга': 'TOP', 'tonga': 'TOP',
    'самоа': 'WST', 'samoa': 'WST',
    'папуа новая гвинея': 'PGK', 'papua new guinea': 'PGK',
}

