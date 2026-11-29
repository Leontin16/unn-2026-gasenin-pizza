"""Update dispatcher and pizza-order conversation handler."""

from typing import Any

from bot.catalog import DRINKS, PIZZAS, SIZES, inline_keyboard
from bot.messenger import Messenger
from bot.models import Order
from bot.storage import OrderStorage


class Dispatcher:
    """Route messages and callback queries through the order workflow."""

    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.messenger = messenger
        self.storage = storage

    def dispatch(self, update: dict[str, Any]) -> None:
        message = update.get("message")
        if isinstance(message, dict):
            self._handle_message(message)
            return
        callback_query = update.get("callback_query")
        if isinstance(callback_query, dict):
            self._handle_callback(callback_query)

    def _handle_message(self, message: dict[str, Any]) -> None:
        sender = message.get("from")
        chat = message.get("chat")
        text = message.get("text")
        if not isinstance(sender, dict) or not isinstance(chat, dict):
            return
        user_id = sender.get("id")
        chat_id = chat.get("id")
        if not isinstance(user_id, int) or not isinstance(chat_id, int):
            return
        if not isinstance(text, str):
            return

        if text == "/start":
            self.storage.delete_order(user_id)
            self.storage.save_order(Order(user_id=user_id, step="pizza"))
            self.messenger.send_message(
                chat_id,
                "Выберите пиццу:",
                inline_keyboard(PIZZAS),
            )
        else:
            self.messenger.send_message(
                chat_id,
                "Чтобы оформить заказ, отправьте /start.",
            )

    def _handle_callback(self, callback: dict[str, Any]) -> None:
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

        next_order, text, keyboard = self._apply_selection(order, callback_data)
        if text is None:
            self.messenger.answer_callback_query(callback_id)
            return

        if next_order is None:
            self.storage.delete_order(user_id)
        else:
            self.storage.save_order(next_order)

        self.messenger.delete_message(chat_id, message_id)
        self.messenger.send_message(chat_id, text, keyboard)
        self.messenger.answer_callback_query(callback_id)

    @staticmethod
    def _apply_selection(
        order: Order,
        callback_data: str,
    ) -> tuple[Order | None, str | None, dict[str, Any] | None]:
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
