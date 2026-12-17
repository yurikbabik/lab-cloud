"""Історія вимірювань: GET /sensors/{sensor_id}/history?from=...&to=...&limit=..."""
import json
from datetime import datetime, timezone

from db import get_connection

DEFAULT_LIMIT, MAX_LIMIT = 100, 1000


def respond(status, body):
    return {"statusCode": status, "headers": {"content-type": "application/json"}, "body": json.dumps(body)}


def parse_time(name, text):
    try:
        # У рядку запиту "+" означає пробіл, тому +00:00 приходить як " 00:00"
        value = datetime.fromisoformat(text.replace(" ", "+"))
    except ValueError:
        raise ValueError(f"{name} must be ISO 8601, for example 2026-12-17T10:00:00Z")
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def to_json(row):
    return {
        "sensor_id": row["sensor_id"],
        "sensor_type": row["sensor_type"],
        "value": row["value"],
        "unit": row["unit"],
        "location": {"lat": row["lat"], "lon": row["lon"]},
        "measured_at": row["measured_at"].isoformat(timespec="milliseconds") + "Z",
        "is_anomaly": bool(row["is_anomaly"]),
        "details": json.loads(row["details"]),
    }


def handler(event, context):
    params = event.get("queryStringParameters") or {}
    sql = "SELECT * FROM measurements WHERE sensor_id = %s"
    args = [event["pathParameters"]["sensor_id"]]
    try:
        if "from" in params:
            sql += " AND measured_at >= %s"
            args.append(parse_time("from", params["from"]))
        if "to" in params:
            sql += " AND measured_at <= %s"
            args.append(parse_time("to", params["to"]))
        limit = params.get("limit", str(DEFAULT_LIMIT))
        if not (limit.isascii() and limit.isdigit() and 1 <= int(limit) <= MAX_LIMIT):
            raise ValueError(f"limit must be a number from 1 to {MAX_LIMIT}")
    except ValueError as e:
        return respond(400, {"error": str(e)})

    with get_connection().cursor() as cursor:
        cursor.execute(sql + " ORDER BY measured_at DESC LIMIT %s", args + [int(limit)])
        return respond(200, [to_json(row) for row in cursor.fetchall()])
