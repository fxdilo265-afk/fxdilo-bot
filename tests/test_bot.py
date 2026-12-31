"""Иҷро: python -m unittest discover -s tests
Барои тести база: TEST_DATABASE_URL-ро ба базаи холии санҷишӣ нишон деҳ.
"""
import asyncio
import os
import subprocess
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ["BOT_TOKEN"] = "test-token"
os.environ["WEBHOOK_SECRET"] = "test-secret"
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL", "")

import bot
import storage


def update(user_id, text="/x"):
    return SimpleNamespace(
        effective_user=SimpleNamespace(id=user_id, first_name="Test"),
        message=SimpleNamespace(text=text, reply_text=AsyncMock()),
    )


class WebhookTest(unittest.TestCase):
    def setUp(self):
        bot.subscribers.clear()
        bot.recent_signals.clear()
        self.client = bot.app_flask.test_client()
        patcher = patch.object(bot, "Bot")
        self.send = patcher.start().return_value.send_message = AsyncMock()
        self.addCleanup(patcher.stop)

    def post(self, symbol, secret="test-secret"):
        return self.client.post(f"/webhook/{secret}", json={"symbol": symbol, "direction": "LONG"})

    def chats(self):
        return [c.kwargs["chat_id"] for c in self.send.call_args_list]

    def test_gold_goes_to_channel_and_matching_subscribers(self):
        bot.subscribers.update({
            1: {"pairs": ["XAUUSD"], "name": "a"},
            2: {"pairs": ["ALL"], "name": "b"},
            3: {"pairs": ["EURUSD"], "name": "c"},
        })
        self.assertEqual(self.post("XAUUSD").status_code, 200)
        self.assertEqual(self.chats(), [bot.CHANNEL, 1, 2])

    def test_forex_does_not_go_to_channel(self):
        self.post("EURUSD")
        self.assertEqual(self.chats(), [])
        self.assertEqual(self.client.get("/api/signals").json["signals"][0]["symbol"], "EURUSD")

    def test_wrong_secret_is_rejected(self):
        self.assertEqual(self.post("XAUUSD", "wrong").status_code, 404)
        self.assertEqual(self.chats(), [])


class ConfigTest(unittest.TestCase):
    def test_missing_secret_stops_startup(self):
        for name in ("BOT_TOKEN", "WEBHOOK_SECRET"):
            env = {**os.environ, name: ""}
            r = subprocess.run([sys.executable, "-c", "import bot"], cwd=ROOT, env=env,
                               capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn(name, r.stderr)


class CommandTest(unittest.TestCase):
    def test_every_command_saves(self):
        bot.subscribers.clear()
        cases = [
            (bot.cmd_start, "/start", []), (bot.cmd_gold, "/gold", ["XAUUSD"]),
            (bot.cmd_pair, "/pair_BTCUSDT", ["XAUUSD", "BTCUSDT"]),
            (bot.cmd_all, "/all", ["ALL"]), (bot.cmd_stop, "/stop", []),
        ]
        for command, text, pairs in cases:
            with patch.object(storage, "save_subscriber") as save:
                asyncio.run(command(update(7, text), None))
            save.assert_called_once()
            self.assertEqual(save.call_args.args[1]["pairs"], pairs)
        for command in (bot.cmd_forex, bot.cmd_crypto):
            with patch.object(storage, "save_subscriber") as save:
                asyncio.run(command(update(8), None))
            save.assert_called_once()


@unittest.skipUnless(storage.DATABASE_URL, "TEST_DATABASE_URL нест")
class StorageTest(unittest.TestCase):
    def test_subscribers_survive_restart(self):
        storage.load_subscribers()
        big_id = 7_000_000_000
        storage.save_subscriber(big_id, {"pairs": ["XAUUSD"], "name": "Test"})
        storage.save_subscriber(big_id, {"pairs": ["ALL"], "name": "Test"})
        self.assertEqual(storage.load_subscribers()[big_id], {"pairs": ["ALL"], "name": "Test"})


if __name__ == "__main__":
    unittest.main()
