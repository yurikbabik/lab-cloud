"""Підключення до MySQL і таблиця вимірювань. Спільне для обробника та читання історії."""
import os
import ssl

import pymysql

# UNIQUE виконує дві ролі: не пускає дублі та пришвидшує пошук за датчиком і часом
SCHEMA = """
CREATE TABLE IF NOT EXISTS measurements (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
    sensor_id   VARCHAR(64) NOT NULL,
    sensor_type ENUM('temperature', 'humidity', 'illuminance') NOT NULL,
    value       DOUBLE NOT NULL,
    unit        VARCHAR(8) NOT NULL,
    lat         DOUBLE NOT NULL,
    lon         DOUBLE NOT NULL,
    measured_at DATETIME(6) NOT NULL,
    is_anomaly  BOOLEAN NOT NULL,
    details     JSON NOT NULL,
    created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_sensor_time (sensor_id, measured_at)
)
"""

connection = None


def tls_context():
    # Трафік шифрується; сертифікат не перевіряється, бо база доступна лише всередині VPC
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context


def get_connection():
    """Одне підключення на екземпляр функції: наступні виклики використовують його повторно."""
    global connection
    if connection is not None:
        try:
            connection.ping(reconnect=True)
            return connection
        except pymysql.Error:
            connection = None
    new = pymysql.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
        connect_timeout=5,
        ssl=tls_context(),
    )
    with new.cursor() as cursor:
        cursor.execute("SHOW TABLES LIKE 'measurements'")
        if not cursor.fetchone():
            cursor.execute(SCHEMA)
    connection = new
    return connection
