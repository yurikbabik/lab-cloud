"""Обробник-диспетчер: отримує пакет повідомлень із черги, обробляє за типом датчика, пише в базу."""
import json
import logging
from datetime import datetime

from db import get_connection

log = logging.getLogger()
log.setLevel(logging.INFO)


def process_temperature(cursor, m, measured_at):
    """Зводить до градусів Цельсія і позначає значення поза звичайними межами."""
    celsius = m["value"] if m["unit"] == "C" else (m["value"] - 32) * 5 / 9
    if celsius < -273.15:
        raise ValueError(f"temperature {celsius} C is below absolute zero")
    details = {"fahrenheit": round(celsius * 9 / 5 + 32, 2)}
    return round(celsius, 2), "C", not 10 <= celsius <= 35, details


def process_humidity(cursor, m, measured_at):
    """Перевіряє, що відсоток можливий, і визначає рівень вологості."""
    value = m["value"]
    if not 0 <= value <= 100:
        raise ValueError(f"humidity {value}% is impossible")
    level = "dry" if value < 30 else "humid" if value > 70 else "normal"
    return value, "%", level != "normal", {"level": level}


def process_illuminance(cursor, m, measured_at):
    """Рахує зміну від попереднього вимірювання; різкий стрибок - аномалія."""
    value = m["value"]
    if value < 0:
        raise ValueError(f"illuminance {value} lx is negative")
    cursor.execute(
        "SELECT value FROM measurements WHERE sensor_id = %s AND measured_at < %s "
        "ORDER BY measured_at DESC LIMIT 1",
        (m["sensor_id"], measured_at),
    )
    previous = cursor.fetchone()
    delta = round(value - previous["value"], 2) if previous else None
    return value, "lx", delta is not None and abs(delta) > 500, {"delta": delta}


PROCESSORS = {
    "temperature": process_temperature,
    "humidity": process_humidity,
    "illuminance": process_illuminance,
}


def save(cursor, m, measured_at, value, unit, is_anomaly, details):
    # Повторна доставка: рядок із таким sensor_id і measured_at уже є, нового не буде
    cursor.execute(
        "INSERT INTO measurements "
        "(sensor_id, sensor_type, value, unit, lat, lon, measured_at, is_anomaly, details) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) "
        "ON DUPLICATE KEY UPDATE sensor_id = sensor_id",
        (m["sensor_id"], m["sensor_type"], value, unit, m["location"]["lat"], m["location"]["lon"],
         measured_at, is_anomaly, json.dumps(details)),
    )
    return cursor.rowcount == 1


def handler(event, context):
    # Немає підключення до бази - помилка всього виклику, і весь пакет повернеться в чергу
    connection = get_connection()
    failures, saved, duplicates, anomalies = [], 0, 0, 0

    for record in event["Records"]:
        try:
            m = json.loads(record["body"])
            measured_at = datetime.fromisoformat(m["measured_at"]).replace(tzinfo=None)
            with connection.cursor() as cursor:
                result = PROCESSORS[m["sensor_type"]](cursor, m, measured_at)
                if save(cursor, m, measured_at, *result):
                    saved += 1
                    anomalies += result[2]
                else:
                    duplicates += 1
        except Exception as e:
            # Одне погане повідомлення не зупиняє решту: у чергу повернеться лише воно
            log.error("Failed %s: %s: %s", record["messageId"], type(e).__name__, e)
            failures.append({"itemIdentifier": record["messageId"]})

    log.info("Received %d, saved %d, anomalies %d, duplicates %d, failed %d",
             len(event["Records"]), saved, anomalies, duplicates, len(failures))
    return {"batchItemFailures": failures}
