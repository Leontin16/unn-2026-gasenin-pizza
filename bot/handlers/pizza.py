"""Handler for choosing a pizza."""

from typing import Any

from bot.catalog import PIZZAS, SIZES, inline_keyboard
from bot.handlers.base import BaseHandler
from bot.models import Order


class PizzaSelectionHandler(BaseHandler):
    """Accept a pizza choice while the order is at the pizza step."""

    def can_handle(self, update: dict[str, Any]) -> bool:
        context = self.get_callback_context(update)
        return (
            context is not None
            and context.order.step == "pizza"
            and context.data in PIZZAS
        )

    def handle(self, update: dict[str, Any]) -> None:
        context = self.get_callback_context(update)
        if context is None or context.order.step != "pizza":
            return
        pizza = PIZZAS.get(context.data)
        if pizza is None:
            return

        self.storage.save_order(
            Order(user_id=context.user_id, step="size", pizza=pizza)
        )
        self.finish_callback(context, "Выберите размер:", inline_keyboard(SIZES))
