"""Handler for choosing a pizza size."""

from typing import Any

from bot.catalog import DRINKS, SIZES, inline_keyboard
from bot.handlers.base import BaseHandler
from bot.models import Order


class SizeSelectionHandler(BaseHandler):
    """Accept a size choice while the order is at the size step."""

    def can_handle(self, update: dict[str, Any]) -> bool:
        context = self.get_callback_context(update)
        return (
            context is not None
            and context.order.step == "size"
            and context.order.pizza is not None
            and context.data in SIZES
        )

    def handle(self, update: dict[str, Any]) -> None:
        context = self.get_callback_context(update)
        if context is None or context.order.step != "size":
            return
        if context.order.pizza is None:
            return
        size = SIZES.get(context.data)
        if size is None:
            return

        self.storage.save_order(
            Order(
                user_id=context.user_id,
                step="drink",
                pizza=context.order.pizza,
                size=size,
            )
        )
        self.finish_callback(context, "Выберите напиток:", inline_keyboard(DRINKS))
