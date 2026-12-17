import os
from contextlib import contextmanager
from threading import BoundedSemaphore, Lock

import mysql.connector
from dotenv import load_dotenv
from mysql.connector.constants import ClientFlag
from mysql.connector.pooling import MySQLConnectionPool

# Локально читає .env; у хмарі файлу немає і змінні приходять від ECS
load_dotenv()

# Відкрити підключення дорого: TLS і перевірка пароля забирають у процесора більше часу,
# ніж сам запит. Тому кожен процес тримає кілька відкритих підключень і використовує їх повторно.
# Разом 5 x 2 процеси x 4 контейнери = 40, стільки мала база витримує
POOL_SIZE = 5
db_slots = BoundedSemaphore(POOL_SIZE)  # решта потоків чекає, поки звільниться підключення
pool = None
pool_lock = Lock()


class DatabaseUnavailable(Exception):
    """База не відповідає: ще стартує, впала або недоступна мережею."""


def get_connection():
    """Вільне підключення з пулу. Якщо воно обірвалося, пул відкриває нове."""
    global pool
    try:
        with pool_lock:
            if pool is None:
                pool = create_pool()
        return pool.get_connection()
    except mysql.connector.ProgrammingError:
        raise  # неправильний пароль чи назва бази: чекати марно
    except mysql.connector.Error as e:
        raise DatabaseUnavailable(str(e)) from e


def create_pool():
    return MySQLConnectionPool(
        pool_name="app",
        pool_size=POOL_SIZE,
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
    """Курсор з автоматичним commit / rollback і поверненням підключення в пул."""
    with db_slots:
        conn = get_connection()
        try:
            yield (cursor := conn.cursor(dictionary=dictionary))
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()  # не закриває, а повертає в пул
