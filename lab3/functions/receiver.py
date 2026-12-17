"""Приймач: перевіряє ключ і поля повідомлення та кладе його в чергу. Дані не обробляє."""
import base64
import hmac
import json
import math
import os
from datetime import datetime, timedelta

import boto3

sqs = boto3.client("sqs")

UNITS = {"temperature": {"C", "F"}, "humidity": {"%"}, "illuminance": {"lx"}}


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def validate(m):
    """Повертає опис помилки або None."""
    if not isinstance(m, dict):
        return "Body must be a JSON object"
    missing = [f for f in ("sensor_id", "sensor_type", "value", "unit", "location", "measured_at") if f not in m]
    if missing:
        return f"Missing fields: {', '.join(missing)}"
    if not isinstance(m["sensor_id"], str) or not 1 <= len(m["sensor_id"]) <= 64:
        return "sensor_id must be a string of 1-64 characters"
    if not isinstance(m["sensor_type"], str) or m["sensor_type"] not in UNITS:
        return f"sensor_type must be one of: {', '.join(UNITS)}"
    if not is_number(m["value"]):
        return "value must be a number"
    if not isinstance(m["unit"], str) or m["unit"] not in UNITS[m["sensor_type"]]:
        return f"unit for {m['sensor_type']} must be one of: {', '.join(sorted(UNITS[m['sensor_type']]))}"
    loc = m["location"]
    if not isinstance(loc, dict) or not is_number(loc.get("lat")) or not is_number(loc.get("lon")):
        return "location must have numeric lat and lon"
    if abs(loc["lat"]) > 90 or abs(loc["lon"]) > 180:
        return "location is out of range"
    try:
        is_utc = datetime.fromisoformat(m["measured_at"]).utcoffset() == timedelta(0)
    except (TypeError, ValueError):
        is_utc = False
    if not is_utc:
        return "measured_at must be ISO 8601 in UTC, for example 2026-12-17T10:00:00.000Z"
    return None


def respond(status, body):
    return {"statusCode": status, "headers": {"content-type": "application/json"}, "body": json.dumps(body)}


def handler(event, context):
    # compare_digest порівнює за однаковий час, тому ключ не вгадати за швидкістю відповіді
    key = event.get("headers", {}).get("x-api-key", "")
    if not hmac.compare_digest(key.encode(), os.environ["API_KEY"].encode()):
        return respond(401, {"error": "Invalid or missing x-api-key"})

    body = event.get("body") or ""
    try:
        if event.get("isBase64Encoded"):
            body = base64.b64decode(body).decode()
        message = json.loads(body)
    except ValueError:
        return respond(400, {"error": "Body is not valid JSON"})

    error = validate(message)
    if error:
        return respond(400, {"error": error})

    result = sqs.send_message(QueueUrl=os.environ["QUEUE_URL"], MessageBody=json.dumps(message))
    return respond(202, {"message_id": result["MessageId"]})
