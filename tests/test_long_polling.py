"""Tests for long polling parameters and update offsets."""

import unittest

from bot.dispatcher import Dispatcher
from bot.long_polling import poll_once
from tests.helpers import FakeMessenger, MemoryStorage


class LongPollingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.storage = MemoryStorage()
        self.messenger = FakeMessenger()
        self.dispatcher = Dispatcher(self.messenger, self.storage)

    def test_empty_poll_keeps_offset_zero_and_sends_required_parameters(self) -> None:
        next_offset = poll_once(self.messenger, self.dispatcher, 0)
        self.assertEqual(next_offset, 0)
        self.assertEqual(
            self.messenger.get_updates_calls[0],
            {
                "offset": 0,
                "timeout": 30,
                "limit": 100,
                "allowed_updates": ["message", "callback_query"],
            },
        )

    def test_update_advances_offset_after_processing(self) -> None:
        self.messenger.updates = [{"update_id": 41, "message": {"text": "/start"}}]
        next_offset = poll_once(self.messenger, self.dispatcher, 0)
        self.assertEqual(next_offset, 42)
        self.assertEqual(self.messenger.get_updates_calls[0]["offset"], 0)

    def test_next_poll_uses_returned_offset(self) -> None:
        self.messenger.updates = [{"update_id": 8, "message": {"text": "/start"}}]
        offset = poll_once(self.messenger, self.dispatcher, 0)
        self.messenger.updates = []
        poll_once(self.messenger, self.dispatcher, offset)
        self.assertEqual(self.messenger.get_updates_calls[1]["offset"], 9)


if __name__ == "__main__":
    unittest.main()
