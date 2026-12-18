"""Base interface and common helpers for update handlers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from bot.messenger import Messenger
from bot.models import Order
from bot.storage import OrderStorage


@dataclass(frozen=True)
class CallbackContext:
    """Validated callback data required to process one button press."""

    callback_id: str
    user_id: int
    chat_id: int
    message_id: int
    data: str
    order: Order


class BaseHandler(ABC):
    """Common dependencies and helpers shared by concrete handlers."""

    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.messenger = messenger
        self.storage = storage

    @abstractmethod
    def can_handle(self, update: dict[str, Any]) -> bool:
        """Return True when this handler owns the update."""
        raise NotImplementedError

    @abstractmethod
    def handle(self, update: dict[str, Any]) -> None:
        """Process an update accepted by can_handle()."""
        raise NotImplementedError

    def get_callback_context(self, update: dict[str, Any]) -> CallbackContext | None:
        """Extract and validate callback data and the user's current order."""
        callback = update.get("callback_query")
        if not isinstance(callback, dict):
            return None

        callback_id = callback.get("id")
        sender = callback.get("from")
        message = callback.get("message")
        data = callback.get("data")
        if not isinstance(callback_id, str):
            return None
        if not isinstance(sender, dict) or not isinstance(message, dict):
            return None
        chat = message.get("chat")
        if not isinstance(chat, dict):
            return None

        user_id = sender.get("id")
        chat_id = chat.get("id")
        message_id = message.get("message_id")
        if not isinstance(user_id, int):
            return None
        if not isinstance(chat_id, int) or not isinstance(message_id, int):
            return None
        if not isinstance(data, str):
            return None

        order = self.storage.get_order(user_id)
        if order is None:
            return None

        return CallbackContext(
            callback_id=callback_id,
            user_id=user_id,
            chat_id=chat_id,
            message_id=message_id,
            data=data,
            order=order,
        )

    def finish_callback(
        self,
        context: CallbackContext,
        text: str,
        reply_markup: dict[str, Any] | None,
    ) -> None:
        """Delete the old menu, send the next one and acknowledge the click."""
        self.messenger.delete_message(context.chat_id, context.message_id)
        self.messenger.send_message(context.chat_id, text, reply_markup)
        self.messenger.answer_callback_query(context.callback_id)
