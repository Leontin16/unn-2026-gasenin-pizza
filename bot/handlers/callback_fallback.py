"""Fallback handler that acknowledges unrecognized button presses."""

from typing import Any

from bot.handlers.base import BaseHandler


class CallbackFallbackHandler(BaseHandler):
    """Acknowledge callback queries not accepted by an order-step handler."""

    def can_handle(self, update: dict[str, Any]) -> bool:
        return isinstance(update.get("callback_query"), dict)

    def handle(self, update: dict[str, Any]) -> None:
        callback = update.get("callback_query")
        if not isinstance(callback, dict):
            return
        callback_id = callback.get("id")
        if isinstance(callback_id, str):
            self.messenger.answer_callback_query(callback_id)
