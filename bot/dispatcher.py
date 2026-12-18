"""Dispatch Telegram updates to separate, explicitly registered handlers."""

from typing import Any

from bot.handlers import HANDLER_TYPES
from bot.handlers.base import BaseHandler
from bot.messenger import Messenger
from bot.storage import OrderStorage


class Dispatcher:
    """Call the first handler whose can_handle() accepts the update."""

    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.handlers: list[BaseHandler] = [
            handler_type(messenger, storage) for handler_type in HANDLER_TYPES
        ]

    def dispatch(self, update: dict[str, Any]) -> None:
        """Pass the update to the first matching handler."""
        for handler in self.handlers:
            if handler.can_handle(update):
                handler.handle(update)
                return
