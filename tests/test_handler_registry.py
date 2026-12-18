"""Tests for the explicit handler registry and handler routing."""

import unittest

from bot.dispatcher import Dispatcher
from bot.handlers.callback_fallback import CallbackFallbackHandler
from bot.handlers.drink import DrinkSelectionHandler
from bot.handlers.message_fallback import MessageFallbackHandler
from bot.handlers.pizza import PizzaSelectionHandler
from bot.handlers.size import SizeSelectionHandler
from bot.handlers.start import StartHandler
from bot.models import Order
from tests.helpers import FakeMessenger, MemoryStorage


class HandlerRegistryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.storage = MemoryStorage()
        self.messenger = FakeMessenger()
        self.dispatcher = Dispatcher(self.messenger, self.storage)

    def test_dispatcher_registers_one_handler_per_order_step(self) -> None:
        self.assertEqual(
            [type(handler) for handler in self.dispatcher.handlers],
            [
                StartHandler,
                PizzaSelectionHandler,
                SizeSelectionHandler,
                DrinkSelectionHandler,
                MessageFallbackHandler,
                CallbackFallbackHandler,
            ],
        )

    def test_start_handler_owns_start_command(self) -> None:
        handler = self.dispatcher.handlers[0]
        update = {
            "message": {
                "text": "/start",
                "from": {"id": 1},
                "chat": {"id": 2},
            }
        }
        self.assertTrue(handler.can_handle(update))

    def test_pizza_size_and_drink_handlers_own_their_steps(self) -> None:
        pizza_handler = next(
            h for h in self.dispatcher.handlers if isinstance(h, PizzaSelectionHandler)
        )
        size_handler = next(
            h for h in self.dispatcher.handlers if isinstance(h, SizeSelectionHandler)
        )
        drink_handler = next(
            h for h in self.dispatcher.handlers if isinstance(h, DrinkSelectionHandler)
        )

        self.storage.save_order(Order(user_id=7, step="pizza"))
        pizza_update = {
            "callback_query": {
                "id": "pizza",
                "from": {"id": 7},
                "message": {
                    "message_id": 1,
                    "chat": {"id": 70},
                },
                "data": "pepperoni",
            }
        }
        self.assertTrue(pizza_handler.can_handle(pizza_update))
        self.assertFalse(size_handler.can_handle(pizza_update))
        self.assertFalse(drink_handler.can_handle(pizza_update))

        self.storage.save_order(Order(user_id=7, step="size", pizza="Пепперони"))
        size_update = {
            "callback_query": {**pizza_update["callback_query"], "data": "large"}
        }
        self.assertFalse(pizza_handler.can_handle(size_update))
        self.assertTrue(size_handler.can_handle(size_update))
        self.assertFalse(drink_handler.can_handle(size_update))

        self.storage.save_order(
            Order(
                user_id=7,
                step="drink",
                pizza="Пепперони",
                size="Большая",
            )
        )
        drink_update = {
            "callback_query": {**pizza_update["callback_query"], "data": "cola"}
        }
        self.assertFalse(pizza_handler.can_handle(drink_update))
        self.assertFalse(size_handler.can_handle(drink_update))
        self.assertTrue(drink_handler.can_handle(drink_update))


if __name__ == "__main__":
    unittest.main()
