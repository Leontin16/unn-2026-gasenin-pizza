"""Fallback handler for text messages not claimed by other handlers."""

from typing import Any

from bot.handlers.base import BaseHandler


class MessageFallbackHandler(BaseHandler):
    """Tell the user how to start an order when text is not recognized."""

    priority = -100

    def can_handle(self, update: dict[str, Any]) -> bool:
        message = update.get("message")
        return isinstance(message, dict) and isinstance(message.get("text"), str)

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
