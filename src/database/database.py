import sqlite3
import logging
from typing import Optional, List, Tuple
from datetime import datetime

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_name: str = "travel_wallet.db"):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Получение соединения с базой данных"""
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Инициализация базы данных и создание таблиц"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Таблица пользователей
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    active_trip_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """)
                
                # Таблица путешествий
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS trips (
                    trip_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    trip_name TEXT NOT NULL,
                    home_country TEXT NOT NULL,
                    destination_country TEXT NOT NULL,
                    home_currency TEXT NOT NULL,
                    destination_currency TEXT NOT NULL,
                    exchange_rate REAL NOT NULL,
                    initial_amount_home REAL NOT NULL,
                    initial_amount_destination REAL NOT NULL,
                    current_balance_home REAL NOT NULL,
                    current_balance_destination REAL NOT NULL,
                    is_active BOOLEAN DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
                """)
                
                # Таблица расходов
                cursor.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trip_id INTEGER NOT NULL,
                    amount_destination REAL NOT NULL,
                    amount_home REAL NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (trip_id) REFERENCES trips (trip_id)
                )
                """)
                
                conn.commit()
                logger.info("База данных успешно инициализирована")
        
        except Exception as e:
            logger.error(f"Ошибка инициализации базы данных: {e}")
            raise
    
    def add_user(self, user_id: int, username: str = None, first_name: str = None, last_name: str = None):
        """Добавление нового пользователя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                INSERT OR REPLACE INTO users (user_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
                """, (user_id, username, first_name, last_name))
                conn.commit()
                logger.info(f"Пользователь {user_id} добавлен в базу")
        except Exception as e:
            logger.error(f"Ошибка добавления пользователя: {e}")
            raise
    
    def create_trip(self, user_id: int, trip_name: str, home_country: str, destination_country: str,
                   home_currency: str, destination_currency: str, exchange_rate: float,
                   initial_amount_home: float) -> int:
        """Создание нового путешествия"""
        try:
            initial_amount_destination = initial_amount_home * exchange_rate
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Деактивируем все текущие путешествия пользователя
                cursor.execute("UPDATE trips SET is_active = 0 WHERE user_id = ?", (user_id,))
                
                # Создаем новое путешествие
                cursor.execute("""
                INSERT INTO trips (user_id, trip_name, home_country, destination_country,
                                 home_currency, destination_currency, exchange_rate,
                                 initial_amount_home, initial_amount_destination,
                                 current_balance_home, current_balance_destination, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                """, (user_id, trip_name, home_country, destination_country,
                     home_currency, destination_currency, exchange_rate,
                     initial_amount_home, initial_amount_destination,
                     initial_amount_home, initial_amount_destination))
                
                trip_id = cursor.lastrowid
                
                # Обновляем активное путешествие у пользователя
                cursor.execute("UPDATE users SET active_trip_id = ? WHERE user_id = ?", (trip_id, user_id))
                
                conn.commit()
                logger.info(f"Создано путешествие {trip_id} для пользователя {user_id}")
                return trip_id
                
        except Exception as e:
            logger.error(f"Ошибка создания путешествия: {e}")
            raise
    
    def get_user_trips(self, user_id: int) -> List[Tuple]:
        """Получение всех путешествий пользователя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                SELECT trip_id, trip_name, home_country, destination_country,
                       home_currency, destination_currency, exchange_rate,
                       current_balance_home, current_balance_destination, is_active
                FROM trips WHERE user_id = ?
                ORDER BY created_at DESC
                """, (user_id,))
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Ошибка получения путешествий: {e}")
            return []
    
    def get_active_trip(self, user_id: int) -> Optional[Tuple]:
        """Получение активного путешествия пользователя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                SELECT trip_id, trip_name, home_country, destination_country,
                       home_currency, destination_currency, exchange_rate,
                       current_balance_home, current_balance_destination
                FROM trips WHERE user_id = ? AND is_active = 1
                """, (user_id,))
                return cursor.fetchone()
        except Exception as e:
            logger.error(f"Ошибка получения активного путешествия: {e}")
            return None
    
    def switch_active_trip(self, user_id: int, trip_id: int):
        """Переключение активного путешествия"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Деактивируем все путешествия пользователя
                cursor.execute("UPDATE trips SET is_active = 0 WHERE user_id = ?", (user_id,))
                
                # Активируем выбранное путешествие
                cursor.execute("UPDATE trips SET is_active = 1 WHERE trip_id = ? AND user_id = ?", 
                             (trip_id, user_id))
                
                # Обновляем активное путешествие у пользователя
                cursor.execute("UPDATE users SET active_trip_id = ? WHERE user_id = ?", (trip_id, user_id))
                
                conn.commit()
                logger.info(f"Переключено на путешествие {trip_id} для пользователя {user_id}")
                
        except Exception as e:
            logger.error(f"Ошибка переключения путешествия: {e}")
            raise
    
    def add_expense(self, trip_id: int, amount_destination: float, amount_home: float, description: str = None):
        """Добавление расхода"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Добавляем расход
                cursor.execute("""
                INSERT INTO expenses (trip_id, amount_destination, amount_home, description)
                VALUES (?, ?, ?, ?)
                """, (trip_id, amount_destination, amount_home, description))
                
                # Обновляем баланс путешествия
                cursor.execute("""
                UPDATE trips 
                SET current_balance_destination = current_balance_destination - ?,
                    current_balance_home = current_balance_home - ?
                WHERE trip_id = ?
                """, (amount_destination, amount_home, trip_id))
                
                conn.commit()
                logger.info(f"Добавлен расход {amount_destination} для путешествия {trip_id}")
                
        except Exception as e:
            logger.error(f"Ошибка добавления расхода: {e}")
            raise
    
    def get_trip_expenses(self, trip_id: int, limit: int = 10) -> List[Tuple]:
        """Получение истории расходов путешествия"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                SELECT amount_destination, amount_home, description, created_at
                FROM expenses WHERE trip_id = ?
                ORDER BY created_at DESC
                LIMIT ?
                """, (trip_id, limit))
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Ошибка получения расходов: {e}")
            return []
    
    def update_exchange_rate(self, trip_id: int, new_rate: float):
        """Обновление курса обмена для путешествия с пересчётом баланса"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Получаем текущий баланс в домашней валюте
                cursor.execute("""
                SELECT current_balance_home FROM trips WHERE trip_id = ?
                """, (trip_id,))
                result = cursor.fetchone()
                
                if result:
                    balance_home = result[0]
                    # Пересчитываем баланс в валюте назначения по новому курсу
                    new_balance_destination = balance_home * new_rate
                    
                    # Обновляем курс и баланс в валюте назначения
                    cursor.execute("""
                    UPDATE trips 
                    SET exchange_rate = ?, 
                        current_balance_destination = ?
                    WHERE trip_id = ?
                    """, (new_rate, new_balance_destination, trip_id))
                    
                    conn.commit()
                    logger.info(f"Обновлен курс для путешествия {trip_id}: {new_rate}, новый баланс: {new_balance_destination}")
                else:
                    logger.error(f"Путешествие {trip_id} не найдено")
                    
        except Exception as e:
            logger.error(f"Ошибка обновления курса: {e}")
            raise
