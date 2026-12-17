"""Тести приймача і обробки. База і AWS не потрібні: вони підмінені.

Запуск з папки lab3: python -m unittest discover tests
"""
import json
import os
import sys
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).parents[1] / "functions"))
sys.modules.setdefault("boto3", MagicMock())
os.environ.update(API_KEY="secret", QUEUE_URL="queue")

import processor
import receiver

GOOD = {
    "sensor_id": "temp-1", "sensor_type": "temperature", "value": 21.5, "unit": "C",
    "location": {"lat": 48.9, "lon": 24.7}, "measured_at": "2026-12-17T10:00:00.000Z",
}
NOW = datetime(2026, 12, 17)


class TestReceiver(unittest.TestCase):
    def call(self, body, key="secret"):
        body = body if isinstance(body, str) else json.dumps(body)
        with patch.object(receiver, "sqs") as self.sqs:
            self.sqs.send_message.return_value = {"MessageId": "id-1"}
            return receiver.handler({"headers": {"x-api-key": key}, "body": body}, None)

    def test_good_message_goes_to_queue(self):
        response = self.call(GOOD)
        self.assertEqual(response["statusCode"], 202)
        self.assertEqual(json.loads(response["body"]), {"message_id": "id-1"})
        self.sqs.send_message.assert_called_once()

    def test_wrong_key_is_401(self):
        self.assertEqual(self.call(GOOD, key="wrong")["statusCode"], 401)
        self.assertEqual(receiver.handler({"headers": {}, "body": "{}"}, None)["statusCode"], 401)

    def test_bad_messages_are_400(self):
        bad = ["not json", "[]", {k: v for k, v in GOOD.items() if k != "value"}]
        bad += [GOOD | change for change in (
            {"sensor_id": ""}, {"sensor_id": 5}, {"sensor_type": "camera"}, {"sensor_type": []}, {"value": "21"},
            {"value": True}, {"unit": "kg"}, {"location": {"lat": 48}}, {"location": {"lat": 99, "lon": 0}},
            {"measured_at": "yesterday"}, {"measured_at": "2026-12-17T10:00:00"},
            {"measured_at": "2026-12-17T10:00:00+02:00"}, {"measured_at": 5})]
        for body in bad:
            with self.subTest(body):
                response = self.call(body)
                self.assertEqual(response["statusCode"], 400)
                self.assertIn("error", json.loads(response["body"]))
                self.sqs.send_message.assert_not_called()


class TestProcessing(unittest.TestCase):
    def test_temperature(self):
        self.assertEqual(processor.process_temperature(None, GOOD, NOW), (21.5, "C", False, {"fahrenheit": 70.7}))
        value, unit, anomaly, _ = processor.process_temperature(None, {"value": 212, "unit": "F"}, NOW)
        self.assertEqual((value, unit, anomaly), (100, "C", True))

    def test_humidity(self):
        self.assertEqual(processor.process_humidity(None, {"value": 50}, NOW), (50, "%", False, {"level": "normal"}))
        self.assertTrue(processor.process_humidity(None, {"value": 92}, NOW)[2])
        with self.assertRaises(ValueError):
            processor.process_humidity(None, {"value": 150}, NOW)

    def test_illuminance_compares_with_previous(self):
        cursor = MagicMock()
        for previous, expected in ((None, (False, None)), ({"value": 490}, (False, 10)), ({"value": 3000}, (True, -2500))):
            cursor.fetchone.return_value = previous
            _, _, anomaly, details = processor.process_illuminance(cursor, {"sensor_id": "l", "value": 500}, NOW)
            self.assertEqual((anomaly, details["delta"]), expected)

    def test_one_bad_message_does_not_stop_the_rest(self):
        records = [{"messageId": "good", "body": json.dumps(GOOD)}, {"messageId": "bad", "body": "oops"}]
        with patch.object(processor, "get_connection"):
            result = processor.handler({"Records": records}, None)
        self.assertEqual(result, {"batchItemFailures": [{"itemIdentifier": "bad"}]})


if __name__ == "__main__":
    unittest.main()
