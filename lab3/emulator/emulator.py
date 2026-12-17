"""Емулятор трьох датчиків: кожен у своєму потоці надсилає вимірювання зі своєю частотою.

Налаштування - у config.json. Змінні середовища INGEST_URL, API_KEY і DURATION_SECONDS
мають перевагу над файлом, тому ключ доступу не потрібно записувати в репозиторій.
"""
import json
import logging
import os
import random
import signal
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("emulator")

MIN_INTERVAL_MS, MAX_INTERVAL_MS = 20, 100
REPORT_EVERY_SECONDS = 5
# Відповідь іде довше, ніж пауза між вимірюваннями, тому запити надсилаються паралельно.
# 8 на всі датчики разом: у новому акаунті AWS одночасно працює лише близько 10 функцій,
# і ще 2 місця потрібні обробнику черги
PARALLEL_REQUESTS = 8

# Для кожного типу: одиниця, звичайні межі, крок зміни і рідкісний стрибок-аномалія
SENSOR_TYPES = {
    "temperature": {"unit": "C", "low": 18, "high": 26, "step": 0.1, "spike": 48},
    "humidity": {"unit": "%", "low": 35, "high": 60, "step": 0.3, "spike": 92},
    "illuminance": {"unit": "lx", "low": 200, "high": 800, "step": 5, "spike": 3000},
}
SPIKE_PROBABILITY = 0.005

stop = threading.Event()
slots = threading.Semaphore(PARALLEL_REQUESTS)
thread_data = threading.local()


def get_session():
    """Одна Session на потік: тримає з'єднання відкритим, щоб не встановлювати його щоразу."""
    if not hasattr(thread_data, "session"):
        thread_data.session = requests.Session()
    return thread_data.session


def load_config():
    path = Path(os.getenv("CONFIG_PATH", Path(__file__).parent / "config.json"))
    config = json.loads(path.read_text(encoding="utf-8"))
    config["ingest_url"] = os.getenv("INGEST_URL") or config["ingest_url"]
    config["api_key"] = os.getenv("API_KEY", "")
    config["duration_seconds"] = float(os.getenv("DURATION_SECONDS") or config["duration_seconds"])
    for sensor in config["sensors"]:
        if sensor["sensor_type"] not in SENSOR_TYPES:
            raise SystemExit(f"{sensor['sensor_id']}: невідомий тип {sensor['sensor_type']}")
        if not MIN_INTERVAL_MS <= sensor["interval_ms"] <= MAX_INTERVAL_MS:
            raise SystemExit(f"{sensor['sensor_id']}: interval_ms має бути від {MIN_INTERVAL_MS} до {MAX_INTERVAL_MS}")
    if not config["api_key"]:
        raise SystemExit("Не задано API_KEY")
    return config


class Sensor:
    def __init__(self, settings, url, api_key, pool):
        self.pool = pool
        self.settings = settings
        self.profile = SENSOR_TYPES[settings["sensor_type"]]
        self.value = (self.profile["low"] + self.profile["high"]) / 2
        self.url = url
        self.headers = {"x-api-key": api_key}
        self.sent = 0
        self.errors = 0
        self.last_error = ""
        self.lock = threading.Lock()

    def next_value(self):
        """Значення плавно змінюється у звичайних межах, зрідка буває різкий стрибок."""
        p = self.profile
        self.value += random.uniform(-p["step"], p["step"])
        self.value = min(max(self.value, p["low"]), p["high"])
        return p["spike"] if random.random() < SPIKE_PROBABILITY else round(self.value, 2)

    def measure(self):
        return {
            "sensor_id": self.settings["sensor_id"],
            "sensor_type": self.settings["sensor_type"],
            "value": self.next_value(),
            "unit": self.profile["unit"],
            "location": self.settings["location"],
            "measured_at": datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z"),
        }

    def send(self, message):
        try:
            response = get_session().post(self.url, json=message, headers=self.headers, timeout=10)
            error = "" if response.status_code == 202 else f"HTTP {response.status_code}: {response.text[:200]}"
        except requests.RequestException as e:
            error = type(e).__name__
        finally:
            slots.release()
        with self.lock:
            if error:
                self.errors += 1
                self.last_error = error
            else:
                self.sent += 1

    def run(self):
        interval = self.settings["interval_ms"] / 1000
        next_time = time.monotonic()
        while not stop.is_set():
            # Якщо приймач не встигає, датчик чекає, а не накопичує запити в пам'яті
            slots.acquire()
            self.pool.submit(self.send, self.measure())
            next_time = max(next_time + interval, time.monotonic())
            stop.wait(next_time - time.monotonic())


def report(sensors, started):
    parts = [f"{s.settings['sensor_id']}: {s.sent}" for s in sensors]
    sent, errors = sum(s.sent for s in sensors), sum(s.errors for s in sensors)
    log.info("%4.0f с | надіслано %d (%s) | помилок %d", time.monotonic() - started, sent, ", ".join(parts), errors)
    for s in sensors:
        if s.last_error:
            log.warning("%s: остання помилка: %s", s.settings["sensor_id"], s.last_error)
            s.last_error = ""


def main():
    config = load_config()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stop.set())

    pool = ThreadPoolExecutor(PARALLEL_REQUESTS)
    sensors = [Sensor(s, config["ingest_url"], config["api_key"], pool) for s in config["sensors"]]
    log.info("Надсилаю на %s протягом %.0f с", config["ingest_url"], config["duration_seconds"])
    for s in sensors:
        log.info("%s (%s): кожні %d мс", s.settings["sensor_id"], s.settings["sensor_type"], s.settings["interval_ms"])

    started = time.monotonic()
    threads = [threading.Thread(target=s.run) for s in sensors]
    for t in threads:
        t.start()
    deadline = started + config["duration_seconds"]
    while not stop.is_set() and time.monotonic() < deadline:
        stop.wait(min(REPORT_EVERY_SECONDS, max(0, deadline - time.monotonic())))
        report(sensors, started)
    stop.set()
    for t in threads:
        t.join()
    pool.shutdown(wait=True)
    log.info("Завершено")
    report(sensors, started)


if __name__ == "__main__":
    main()
