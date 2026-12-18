"""Fallback handler for unrecognized text messages."""

from typing import Any

from bot.handlers.base import BaseHandler


class MessageFallbackHandler(BaseHandler):
    """Tell the user how to start an order for other text messages."""

    def can_handle(self, update: dict[str, Any]) -> bool:
        message = update.get("message")
        if not isinstance(message, dict):
            return False
        text = message.get("text")
        if not isinstance(text, str):
            return False
        parts = text.split(maxsplit=1)
        command = parts[0].split("@", maxsplit=1)[0] if parts else ""
        return command != "/start"

    def handle(self, update: dict[str, Any]) -> None:
        message = update.get("message")
        if not isinstance(message, dict):
            return
        chat = message.get("chat")
        if not isinstance(chat, dict):
            return
        chat_id = chat.get("id")
        if isinstance(chat_id, int):
            self.messenger.send_message(
                chat_id,
                "Чтобы оформить заказ, отправьте /start.",
            )
