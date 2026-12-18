"""Handler for choosing a drink and completing the order."""

from typing import Any

from bot.catalog import DRINKS
from bot.handlers.base import BaseHandler


class DrinkSelectionHandler(BaseHandler):
    """Accept a drink choice and display the completed order."""

    def can_handle(self, update: dict[str, Any]) -> bool:
        context = self.get_callback_context(update)
        return (
            context is not None
            and context.order.step == "drink"
            and context.order.pizza is not None
            and context.order.size is not None
            and context.data in DRINKS
        )

    def handle(self, update: dict[str, Any]) -> None:
        context = self.get_callback_context(update)
        if context is None or context.order.step != "drink":
            return
        if context.order.pizza is None or context.order.size is None:
            return
        drink = DRINKS.get(context.data)
        if drink is None:
            return

        text = f"Ваш заказ: {context.order.pizza}, {context.order.size}, {drink}."
        self.storage.delete_order(context.user_id)
        self.finish_callback(context, text, None)
