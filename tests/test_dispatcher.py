"""Tests for the pizza order conversation."""

import unittest
from typing import Any

from bot.catalog import DRINKS, PIZZAS, SIZES
from bot.dispatcher import Dispatcher
from bot.handlers.order_callback import OrderCallbackHandler
from bot.models import Order
from tests.helpers import FakeMessenger, MemoryStorage


class DispatcherTests(unittest.TestCase):
    def setUp(self) -> None:
        self.storage = MemoryStorage()
        self.messenger = FakeMessenger()
        self.dispatcher = Dispatcher(self.messenger, self.storage)

    def message_update(self, text: str) -> dict[str, Any]:
        return {
            "message": {
                "from": {"id": 1001},
                "chat": {"id": -500},
                "message_id": 1,
                "text": text,
            }
        }

    def callback_update(
        self, callback_data: str, user_id: int = 1001
    ) -> dict[str, Any]:
        return {
            "callback_query": {
                "id": f"callback-{callback_data}",
                "from": {"id": user_id},
                "message": {"message_id": 20, "chat": {"id": -500}},
                "data": callback_data,
            }
        }

    def test_start_opens_pizza_menu_and_uses_user_id_for_storage(self) -> None:
        self.dispatcher.dispatch(self.message_update("/start"))
        self.assertEqual(
            self.storage.get_order(1001), Order(user_id=1001, step="pizza")
        )
        action = self.messenger.actions[0]
        self.assertEqual(action[0:3], ("sendMessage", -500, "Выберите пиццу:"))
        keyboard = action[3]["inline_keyboard"]
        callback_values = [row[0]["callback_data"] for row in keyboard]
        self.assertEqual(
            callback_values,
            ["margherita", "pepperoni", "four_cheese", "hawaiian", "napoletano"],
        )

    def test_repeated_start_resets_previous_order(self) -> None:
        self.storage.save_order(
            Order(user_id=1001, step="drink", pizza="Пепперони", size="Большая")
        )
        self.dispatcher.dispatch(self.message_update("/start"))
        self.assertEqual(
            self.storage.get_order(1001), Order(user_id=1001, step="pizza")
        )

    def test_each_valid_click_calls_delete_send_and_answer_once(self) -> None:
        self.dispatcher.dispatch(self.message_update("/start"))
        self.messenger.actions.clear()
        self.dispatcher.dispatch(self.callback_update("pepperoni"))
        self.assertEqual(
            [action[0] for action in self.messenger.actions],
            ["deleteMessage", "sendMessage", "answerCallbackQuery"],
        )
        self.assertEqual(self.messenger.actions[0], ("deleteMessage", -500, 20))
        self.assertEqual(self.messenger.actions[1][2], "Выберите размер:")
        order = self.storage.get_order(1001)
        self.assertIsNotNone(order)
        assert order is not None
        self.assertEqual((order.pizza, order.step), ("Пепперони", "size"))

    def test_full_order_has_button_labels_and_is_removed_after_completion(self) -> None:
        self.dispatcher.dispatch(self.message_update("/start"))
        self.dispatcher.dispatch(self.callback_update("four_cheese"))
        self.dispatcher.dispatch(self.callback_update("large"))
        self.messenger.actions.clear()
        self.dispatcher.dispatch(self.callback_update("none"))
        self.assertEqual(
            [action[0] for action in self.messenger.actions],
            ["deleteMessage", "sendMessage", "answerCallbackQuery"],
        )
        self.assertEqual(
            self.messenger.actions[1][2],
            "Ваш заказ: Четыре сыра, Большая, Без напитка.",
        )
        self.assertIsNone(self.messenger.actions[1][3])
        self.assertIsNone(self.storage.get_order(1001))

    def test_unknown_text_does_not_crash(self) -> None:
        self.dispatcher.dispatch(self.message_update("хочу пиццу"))
        self.assertEqual(
            self.messenger.actions[0][2],
            "Чтобы оформить заказ, отправьте /start.",
        )

    def test_non_text_message_is_ignored(self) -> None:
        self.dispatcher.dispatch(
            {"message": {"from": {"id": 1001}, "chat": {"id": -500}, "photo": []}}
        )
        self.assertEqual(self.messenger.actions, [])

    def test_all_75_catalog_combinations_are_accepted(self) -> None:
        for pizza in PIZZAS.values():
            for size in SIZES.values():
                for drink in DRINKS.values():
                    order = Order(
                        user_id=1001,
                        step="drink",
                        pizza=pizza,
                        size=size,
                    )
                    next_order, text, keyboard = OrderCallbackHandler._apply_selection(
                        order,
                        next(key for key, value in DRINKS.items() if value == drink),
                    )
                    self.assertIsNone(next_order)
                    self.assertIsNone(keyboard)
                    self.assertEqual(text, f"Ваш заказ: {pizza}, {size}, {drink}.")

    def test_unknown_callback_is_acknowledged_without_crashing(self) -> None:
        self.storage.save_order(Order(user_id=1001, step="pizza"))
        self.dispatcher.dispatch(self.callback_update("unknown"))
        self.assertEqual(
            self.messenger.actions,
            [("answerCallbackQuery", "callback-unknown")],
        )


if __name__ == "__main__":
    unittest.main()
