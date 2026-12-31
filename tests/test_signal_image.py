"""Иҷро: python -m unittest discover -s tests"""
import io
import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["BOT_TOKEN"] = "test-token"
os.environ["WEBHOOK_SECRET"] = "test-secret"

from PIL import Image

import bot
from signal_image import LABEL_GAP, draw_signal, label_positions

GOLD = {"symbol": "XAUUSD", "direction": "LONG", "entry": 2650.5, "sl": "2645.10",
        "tp1": "2653", "tp2": "2656", "tp3": "2,660.0", "timeframe": "5M"}


class ImageTest(unittest.TestCase):
    def test_draws_png(self):
        img = Image.open(io.BytesIO(draw_signal(GOLD, "5M")))
        self.assertEqual((img.format, img.size), ("PNG", (1200, 1200)))

    def test_missing_targets_are_skipped(self):
        self.assertTrue(draw_signal({"symbol": "EURUSD", "entry": "1.1", "sl": "1.2", "tp1": None, "tp2": "NaN"}, ""))

    def test_no_picture_without_prices(self):
        for data in ({}, {"entry": "1.1"}, {"entry": "{{close}}", "sl": "1"}, {"entry": "1", "sl": "1"}):
            self.assertIsNone(draw_signal(data, ""))

    def test_labels_do_not_overlap(self):
        for ys in ([290, 291, 292, 293, 1040], [290, 1037, 1038, 1039, 1040]):
            out = label_positions(ys)
            self.assertTrue(all(b - a >= LABEL_GAP for a, b in zip(out, out[1:])), out)
            self.assertTrue(290 <= out[0] and out[-1] <= 1040, out)


class SendTest(unittest.TestCase):
    def setUp(self):
        bot.subscribers.clear()
        bot.subscribers.update({1: {"pairs": ["ALL"]}, 2: {"pairs": ["XAUUSD"]}, 3: {"pairs": ["EURUSD"]}})
        self.addCleanup(bot.subscribers.clear)
        patcher = patch.object(bot, "Bot")
        self.tg = patcher.start().return_value
        self.addCleanup(patcher.stop)
        self.tg.send_message = AsyncMock()
        self.tg.send_photo = AsyncMock(return_value=SimpleNamespace(photo=[SimpleNamespace(file_id="FILE")]))

    def post(self, data=GOLD):
        return bot.app_flask.test_client().post(f"/webhook/{bot.WEBHOOK_SECRET}", json=data).status_code

    def test_photo_uploaded_once_with_text_as_caption(self):
        self.assertEqual(self.post(), 200)
        calls = [c.kwargs for c in self.tg.send_photo.call_args_list]
        self.assertEqual([c["chat_id"] for c in calls], [bot.CHANNEL, 1, 2])
        self.assertIsInstance(calls[0]["photo"], bytes)
        self.assertEqual([c["photo"] for c in calls[1:]], ["FILE", "FILE"])
        self.assertIn("2650.5", calls[0]["caption"])
        self.tg.send_message.assert_not_called()

    def test_text_when_photo_fails(self):
        self.tg.send_photo.side_effect = RuntimeError("no photo")
        self.assertEqual(self.post(), 200)
        self.assertEqual([c.kwargs["chat_id"] for c in self.tg.send_message.call_args_list], [bot.CHANNEL, 1, 2])

    def test_text_when_drawing_fails(self):
        with patch.object(bot, "draw_signal", side_effect=OSError("font")):
            self.assertEqual(self.post(), 200)
        self.tg.send_photo.assert_not_called()
        self.assertEqual(self.tg.send_message.call_count, 3)


if __name__ == "__main__":
    unittest.main()
