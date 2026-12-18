"""Handler for the /start command."""

from typing import Any

from bot.catalog import PIZZAS, inline_keyboard
from bot.handlers.base import BaseHandler
from bot.models import Order


class StartHandler(BaseHandler):
    """Start a new order and display the pizza menu."""

    def can_handle(self, update: dict[str, Any]) -> bool:
        message = update.get("message")
        if not isinstance(message, dict):
            return False
        text = message.get("text")
        if not isinstance(text, str):
            return False
        parts = text.split(maxsplit=1)
        command = parts[0].split("@", maxsplit=1)[0] if parts else ""
        return command == "/start"

    def handle(self, update: dict[str, Any]) -> None:
        message = update.get("message")
        if not isinstance(message, dict):
            return
        sender = message.get("from")
        chat = message.get("chat")
        if not isinstance(sender, dict) or not isinstance(chat, dict):
            return
        user_id = sender.get("id")
        chat_id = chat.get("id")
        if not isinstance(user_id, int) or not isinstance(chat_id, int):
            return

        self.storage.delete_order(user_id)
        self.storage.save_order(Order(user_id=user_id, step="pizza"))
        self.messenger.send_message(
            chat_id,
            "Выберите пиццу:",
            inline_keyboard(PIZZAS),
        )
