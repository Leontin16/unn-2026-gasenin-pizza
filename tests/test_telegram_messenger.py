"""Tests for Bot API request serialization."""

import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlparse

from bot.telegram_messenger import TelegramMessenger


class FakeResponse:
    def __init__(self, payload: dict[str, object]) -> None:
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self) -> bytes:
        return self.payload


class TelegramMessengerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.messenger = TelegramMessenger("test-token", "http://localhost:8080/")

    @patch("bot.telegram_messenger.urlopen")
    def test_get_updates_sends_all_required_parameters(
        self, urlopen_mock: MagicMock
    ) -> None:
        urlopen_mock.return_value = FakeResponse({"ok": True, "result": []})
        self.messenger.get_updates(0, 30, 100, ["message", "callback_query"])
        call_args = urlopen_mock.call_args
        assert call_args is not None
        request = call_args.args[0]
        query = parse_qs(urlparse(request.full_url).query)
        self.assertEqual(query["offset"], ["0"])
        self.assertEqual(query["timeout"], ["30"])
        self.assertEqual(query["limit"], ["100"])
        self.assertEqual(
            json.loads(query["allowed_updates"][0]),
            ["message", "callback_query"],
        )

    @patch("bot.telegram_messenger.urlopen")
    def test_send_message_uses_json_body(self, urlopen_mock: MagicMock) -> None:
        urlopen_mock.return_value = FakeResponse({"ok": True, "result": {}})
        self.messenger.send_message(-100, "Выберите пиццу:", {"inline_keyboard": []})
        call_args = urlopen_mock.call_args
        assert call_args is not None
        request = call_args.args[0]
        self.assertEqual(
            json.loads(request.data),
            {
                "chat_id": -100,
                "text": "Выберите пиццу:",
                "reply_markup": {"inline_keyboard": []},
            },
        )


if __name__ == "__main__":
    unittest.main()
