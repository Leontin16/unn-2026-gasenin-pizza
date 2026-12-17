"""Common interface for independently-discoverable update handlers."""

from abc import ABC, abstractmethod
from typing import Any, ClassVar

from bot.messenger import Messenger
from bot.storage import OrderStorage


class BaseHandler(ABC):
    """Base class for one Telegram update handler.

    Handlers are discovered automatically from modules in ``bot.handlers``.
    Higher-priority handlers are checked first. A handler should return True
    from ``can_handle`` only for updates it fully owns.
    """

    priority: ClassVar[int] = 0

    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.messenger = messenger
        self.storage = storage

    @abstractmethod
    def can_handle(self, update: dict[str, Any]) -> bool:
        """Return whether this handler accepts the update."""
        raise NotImplementedError

    @abstractmethod
    def handle(self, update: dict[str, Any]) -> None:
        """Process an update accepted by ``can_handle``."""
        raise NotImplementedError
