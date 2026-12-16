import os
from contextlib import contextmanager

import mysql.connector
from dotenv import load_dotenv
from mysql.connector.constants import ClientFlag

# Локально читає .env; у хмарі файлу немає і змінні приходять від ECS
load_dotenv()


class DatabaseUnavailable(Exception):
    """База не відповідає: ще стартує, впала або недоступна мережею."""


def get_connection():
    try:
        return connect()
    except mysql.connector.ProgrammingError:
        raise  # неправильний пароль чи назва бази: чекати марно
    except mysql.connector.Error as e:
        raise DatabaseUnavailable(str(e)) from e


def connect():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "netflix"),
        charset="utf8mb4",
        connection_timeout=5,
        # rowcount = скільки рядків знайдено, а не скільки справді змінилося.
        # Без цього PUT з тими самими даними повертав 404.
        client_flags=[ClientFlag.FOUND_ROWS],
    )


@contextmanager
def db_cursor(dictionary=False):
    """Курсор з автоматичним commit / rollback і гарантованим закриттям з'єднання."""
    conn = get_connection()
    try:
        yield (cursor := conn.cursor(dictionary=dictionary))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
