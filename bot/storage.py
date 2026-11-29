"""Storage interface. Database implementation is kept separate."""

from typing import Protocol

from bot.models import Order


class OrderStorage(Protocol):
    """Interface for saving unfinished orders."""

    def get_order(self, user_id: int) -> Order | None:
        """Return the user's unfinished order, if any."""
        ...

    def save_order(self, order: Order) -> None:
        """Insert or update an unfinished order."""
        ...

    def delete_order(self, user_id: int) -> None:
        """Remove the user's unfinished order."""
        ...
