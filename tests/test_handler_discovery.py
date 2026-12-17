"""Tests for automatic handler discovery."""

import importlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import bot.handlers as handlers_package
from bot.dispatcher import Dispatcher
from tests.helpers import FakeMessenger, MemoryStorage


class HandlerDiscoveryTests(unittest.TestCase):
    def test_builtin_handlers_are_discovered_automatically(self) -> None:
        dispatcher = Dispatcher(FakeMessenger(), MemoryStorage())
        handler_names = {type(handler).__name__ for handler in dispatcher.handlers}

        self.assertEqual(
            handler_names,
            {
                "StartHandler",
                "OrderCallbackHandler",
                "MessageFallbackHandler",
            },
        )

    def test_new_handler_module_is_loaded_without_dispatcher_changes(self) -> None:
        module_name = "bot.handlers.test_extension_handler"
        module_source = """
from typing import Any

from bot.handlers.base import BaseHandler


class TestExtensionHandler(BaseHandler):
    priority = 200

    def can_handle(self, update: dict[str, Any]) -> bool:
        message = update.get("message")
        return isinstance(message, dict) and message.get("text") == "/special"

    def handle(self, update: dict[str, Any]) -> None:
        message = update.get("message")
        if not isinstance(message, dict):
            return
        chat = message.get("chat")
        if not isinstance(chat, dict):
            return
        chat_id = chat.get("id")
        if isinstance(chat_id, int):
            self.messenger.send_message(chat_id, "Новый обработчик подключён")
"""

        with tempfile.TemporaryDirectory() as directory:
            module_path = Path(directory, "test_extension_handler.py")
            module_path.write_text(module_source, encoding="utf-8")
            importlib.invalidate_caches()

            package_paths = [*handlers_package.__path__, directory]
            with patch.object(handlers_package, "__path__", package_paths):
                messenger = FakeMessenger()
                dispatcher = Dispatcher(messenger, MemoryStorage())
                dispatcher.dispatch(
                    {"message": {"chat": {"id": -500}, "text": "/special"}}
                )

            self.assertEqual(
                messenger.actions,
                [
                    (
                        "sendMessage",
                        -500,
                        "Новый обработчик подключён",
                        None,
                    )
                ],
            )

        sys.modules.pop(module_name, None)
        importlib.invalidate_caches()


if __name__ == "__main__":
    unittest.main()
