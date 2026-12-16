"""Готує базу перед стартом застосунку: чекає на неї, створює таблиці, додає тестові дані.

База в хмарі приватна, з ноутбука до неї не підключитися, тому схему створює сам застосунок.
Повторний запуск безпечний: наявні таблиці й дані не змінюються.
"""
import re
import time
from pathlib import Path

from config.db_config import DatabaseUnavailable, db_cursor

SQL_DIR = Path(__file__).parent / "sql"


def wait_for_db(attempts=30, delay=3):
    for attempt in range(1, attempts + 1):
        try:
            with db_cursor():
                return
        except DatabaseUnavailable as e:
            print(f"Database is not ready ({attempt}/{attempts}): {e}", flush=True)
            if attempt == attempts:
                raise
            time.sleep(delay)


def run_script(cursor, name):
    sql = re.sub(r"^\s*--.*$", "", (SQL_DIR / name).read_text(encoding="utf-8"), flags=re.M)
    for statement in sql.split(";"):
        if statement.strip():
            cursor.execute(statement)


def main():
    wait_for_db()
    with db_cursor() as cursor:
        cursor.execute("SHOW TABLES LIKE 'Movies'")
        is_new = not cursor.fetchall()
        run_script(cursor, "schema.sql")
        if is_new:
            run_script(cursor, "seed.sql")
    print("Database is ready" + (" (created)" if is_new else ""), flush=True)


if __name__ == "__main__":
    main()
