"""Локальний приймач, щоб перевірити емулятор без хмари. Нічого не зберігає, лише рахує."""
import json
import os
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

API_KEY = os.getenv("API_KEY", "local-key")
FIELDS = {"sensor_id", "sensor_type", "value", "unit", "location", "measured_at"}
count = 0


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_POST(self):
        global count
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.headers.get("x-api-key") != API_KEY:
            return self.reply(401, {"error": "Invalid API key"})
        try:
            missing = FIELDS - json.loads(body).keys()
        except (ValueError, AttributeError):
            return self.reply(400, {"error": "Body must be a JSON object"})
        if missing:
            return self.reply(400, {"error": f"Missing fields: {', '.join(sorted(missing))}"})
        count += 1
        if count % 100 == 1:
            print(f"#{count}: {body.decode()}", flush=True)
        self.reply(202, {"message_id": str(uuid.uuid4())})

    def reply(self, status, data):
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Локальний приймач слухає порт 8000", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
