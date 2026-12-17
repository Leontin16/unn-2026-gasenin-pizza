"""Handler for inline-button selections in the pizza order flow."""

from typing import Any

from bot.catalog import DRINKS, PIZZAS, SIZES, inline_keyboard
from bot.handlers.base import BaseHandler
from bot.models import Order


class OrderCallbackHandler(BaseHandler):
    """Advance or complete an order after an inline-button selection."""

    priority = 50

    def can_handle(self, update: dict[str, Any]) -> bool:
        return isinstance(update.get("callback_query"), dict)

    def handle(self, update: dict[str, Any]) -> None:
        callback = update.get("callback_query")
        if not isinstance(callback, dict):
            return

        callback_id = callback.get("id")
        sender = callback.get("from")
        message = callback.get("message")
        callback_data = callback.get("data")
        if not isinstance(callback_id, str):
            return
        if not isinstance(sender, dict) or not isinstance(message, dict):
            self.messenger.answer_callback_query(callback_id)
            return

        chat = message.get("chat")
        user_id = sender.get("id")
        message_id = message.get("message_id")
        chat_id = chat.get("id") if isinstance(chat, dict) else None
        if not isinstance(user_id, int):
            self.messenger.answer_callback_query(callback_id)
            return

        if not isinstance(chat_id, int):
            self.messenger.answer_callback_query(callback_id)
            return

        if not isinstance(message_id, int):
            self.messenger.answer_callback_query(callback_id)
            return

        order = self.storage.get_order(user_id)
        if order is None or not isinstance(callback_data, str):
            self.messenger.answer_callback_query(callback_id)
            return

        next_order, text, reply_markup = self._apply_selection(
            order,
            callback_data,
        )
        if text is None:
            self.messenger.answer_callback_query(callback_id)
            return

        if next_order is None:
            self.storage.delete_order(user_id)
        else:
            self.storage.save_order(next_order)

        self.messenger.delete_message(chat_id, message_id)
        self.messenger.send_message(chat_id, text, reply_markup)
        self.messenger.answer_callback_query(callback_id)

    @staticmethod
    def _apply_selection(
        order: Order,
        callback_data: str,
    ) -> tuple[Order | None, str | None, dict[str, Any] | None]:
        """Apply a catalog choice and return the next state and prompt."""
        if order.step == "pizza" and callback_data in PIZZAS:
            updated = Order(
                user_id=order.user_id,
                step="size",
                pizza=PIZZAS[callback_data],
            )
            return updated, "Выберите размер:", inline_keyboard(SIZES)

        if order.step == "size" and callback_data in SIZES and order.pizza:
            updated = Order(
                user_id=order.user_id,
                step="drink",
                pizza=order.pizza,
                size=SIZES[callback_data],
            )
            return updated, "Выберите напиток:", inline_keyboard(DRINKS)

        if (
            order.step == "drink"
            and callback_data in DRINKS
            and order.pizza
            and order.size
        ):
            text = f"Ваш заказ: {order.pizza}, {order.size}, {DRINKS[callback_data]}."
            return None, text, None

        return None, None, None
