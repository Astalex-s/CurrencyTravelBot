# Структура проекта

```
MYCURRENCYAPI/
│
├── main.py                 # 🚀 Главный файл запуска бота
├── requirements.txt        # 📦 Зависимости Python
├── README.md              # 📖 Документация
├── .env                   # 🔐 Токены (создать вручную)
├── .gitignore            # 📝 Игнорируемые файлы
│
└── src/                   # 💻 Исходный код
    │
    ├── core/              # ⚙️ Ядро бота
    │   ├── config.py      # Конфигурация, токены, словарь валют
    │   └── __init__.py
    │
    ├── database/          # 🗄️ База данных
    │   ├── database.py    # SQLite менеджер (users, trips, expenses)
    │   └── __init__.py
    │
    ├── api/              # 🌐 Внешние API
    │   ├── api_service.py # exchangerate.host (конвертация валют)
    │   └── __init__.py
    │
    ├── ui/               # 🎨 Интерфейс
    │   ├── messages.py   # Тексты сообщений
    │   ├── keyboards.py  # Inline клавиатуры
    │   └── __init__.py
    │
    ├── utils/            # 🛠️ Утилиты
    │   ├── utils.py      # Форматирование, валидация
    │   └── __init__.py
    │
    └── handlers/         # 🎯 Обработчики
        ├── commands.py   # Команды (/start, /menu и т.д.)
        ├── callbacks.py  # Inline кнопки
        ├── messages.py   # Текстовые сообщения
        └── __init__.py   # Регистрация всех обработчиков
```

## Запуск

```bash
python main.py
```

## Модули

| Модуль | Описание |
|--------|----------|
| **core** | Конфигурация, настройки, константы |
| **database** | Работа с SQLite (CRUD операции) |
| **api** | Интеграция с exchangerate.host |
| **ui** | Пользовательский интерфейс (тексты + кнопки) |
| **utils** | Вспомогательные функции |
| **handlers** | Обработка событий Telegram |

