"""Test doubles shared by unit tests."""

from typing import Any

from bot.models import Order


class MemoryStorage:
    def __init__(self) -> None:
        self.orders: dict[int, Order] = {}

    def get_order(self, user_id: int) -> Order | None:
        return self.orders.get(user_id)

    def save_order(self, order: Order) -> None:
        self.orders[order.user_id] = order

    def delete_order(self, user_id: int) -> None:
        self.orders.pop(user_id, None)


class FakeMessenger:
    def __init__(self, updates: list[dict[str, Any]] | None = None) -> None:
        self.updates = updates or []
        self.get_updates_calls: list[dict[str, Any]] = []
        self.actions: list[tuple[Any, ...]] = []

    def get_updates(
        self,
        offset: int,
        timeout: int,
        limit: int,
        allowed_updates: list[str],
    ) -> list[dict[str, Any]]:
        self.get_updates_calls.append(
            {
                "offset": offset,
                "timeout": timeout,
                "limit": limit,
                "allowed_updates": allowed_updates,
            }
        )
        return self.updates

    def send_message(
        self,
        chat_id: int,
        text: str,
        reply_markup: dict[str, Any] | None = None,
    ) -> None:
        self.actions.append(("sendMessage", chat_id, text, reply_markup))

    def delete_message(self, chat_id: int, message_id: int) -> None:
        self.actions.append(("deleteMessage", chat_id, message_id))

    def answer_callback_query(self, callback_query_id: str) -> None:
        self.actions.append(("answerCallbackQuery", callback_query_id))
