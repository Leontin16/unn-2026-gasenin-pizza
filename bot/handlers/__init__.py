"""Explicit registry of Telegram update handlers.

Keep the registration order here: start, order steps, then fallbacks.
Adding a handler only requires importing it and adding its class to HANDLER_TYPES.
"""

from bot.handlers.base import BaseHandler
from bot.handlers.callback_fallback import CallbackFallbackHandler
from bot.handlers.drink import DrinkSelectionHandler
from bot.handlers.message_fallback import MessageFallbackHandler
from bot.handlers.pizza import PizzaSelectionHandler
from bot.handlers.size import SizeSelectionHandler
from bot.handlers.start import StartHandler

HANDLER_TYPES: tuple[type[BaseHandler], ...] = (
    StartHandler,
    PizzaSelectionHandler,
    SizeSelectionHandler,
    DrinkSelectionHandler,
    MessageFallbackHandler,
    CallbackFallbackHandler,
)

__all__ = ["HANDLER_TYPES"]
