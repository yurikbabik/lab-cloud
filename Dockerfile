# Зафіксована версія Python і Debian, не latest
FROM python:3.13-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Залежності - окремим шаром ДО коду: змінився код, а pip install береться з кешу
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Користувач без прав root
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app

COPY . .

USER app

EXPOSE 8080

# exec: gunicorn стає головним процесом і коректно отримує сигнал зупинки
CMD ["sh", "-c", "python init_db.py && exec gunicorn --bind 0.0.0.0:8080 --workers 2 --worker-tmp-dir /dev/shm --no-control-socket --access-logfile - app:app"]
