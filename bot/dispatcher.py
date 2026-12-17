"""Automatically discover and dispatch Telegram updates to handlers."""

import importlib
import inspect
import pkgutil
from typing import Any

from bot.handlers.base import BaseHandler
from bot.messenger import Messenger
from bot.storage import OrderStorage


class Dispatcher:
    """Pass each update to the first registered handler that accepts it.

    Concrete ``BaseHandler`` subclasses are discovered in ``bot.handlers``.
    To add behavior, create a new module in that package; this class and the
    application entry point do not need to be changed.
    """

    def __init__(self, messenger: Messenger, storage: OrderStorage) -> None:
        self.handlers: list[BaseHandler] = self._discover_handlers(messenger, storage)

    @staticmethod
    def _discover_handlers(
        messenger: Messenger,
        storage: OrderStorage,
    ) -> list[BaseHandler]:
        package = importlib.import_module("bot.handlers")
        package_path = getattr(package, "__path__", None)
        if package_path is None:
            raise RuntimeError("bot.handlers must be a package")

        handler_classes: list[type[BaseHandler]] = []
        module_names = sorted(
            module_info.name
            for module_info in pkgutil.iter_modules(
                package_path,
                f"{package.__name__}.",
            )
            if not module_info.name.rsplit(".", maxsplit=1)[-1].startswith("_")
        )

        for module_name in module_names:
            module = importlib.import_module(module_name)
            for candidate in vars(module).values():
                if not inspect.isclass(candidate):
                    continue
                if candidate.__module__ != module.__name__:
                    continue
                if candidate is BaseHandler or not issubclass(candidate, BaseHandler):
                    continue
                if inspect.isabstract(candidate):
                    continue
                handler_classes.append(candidate)

        handler_classes.sort(
            key=lambda handler_class: (
                -handler_class.priority,
                handler_class.__module__,
                handler_class.__name__,
            )
        )
        return [handler_class(messenger, storage) for handler_class in handler_classes]

    def dispatch(self, update: dict[str, Any]) -> None:
        """Dispatch an update to the first matching handler."""
        for handler in self.handlers:
            if handler.can_handle(update):
                handler.handle(update)
                return
