import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "1234",
    "database": "stroymaterialy_demo",
    "use_unicode": True,
    "charset": "utf8mb4",
    "use_pure": True,
}


def get_connection():
    """Возвращает подключение к базе данных"""
    return mysql.connector.connect(**DB_CONFIG)