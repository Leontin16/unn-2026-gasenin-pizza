"""Telegram transport interface."""

from typing import Any, Protocol


class Messenger(Protocol):
    """Methods required by the dispatcher and long-polling loop."""

    def get_updates(
        self,
        offset: int,
        timeout: int,
        limit: int,
        allowed_updates: list[str],
    ) -> list[dict[str, Any]]:
        """Fetch updates from the Bot API."""
        ...

    def send_message(
        self,
        chat_id: int,
        text: str,
        reply_markup: dict[str, Any] | None = None,
    ) -> None:
        """Send a text message, optionally with an inline keyboard."""
        ...

    def delete_message(self, chat_id: int, message_id: int) -> None:
        """Delete a message."""
        ...

    def answer_callback_query(self, callback_query_id: str) -> None:
        """Acknowledge a callback query."""
        ...
