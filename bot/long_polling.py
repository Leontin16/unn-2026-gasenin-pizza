"""Long-polling loop for Telegram updates."""

import time
from typing import Any

from bot.catalog import ALLOWED_UPDATES
from bot.dispatcher import Dispatcher
from bot.messenger import Messenger

POLL_TIMEOUT = 30
POLL_LIMIT = 100


def poll_once(
    messenger: Messenger,
    dispatcher: Dispatcher,
    offset: int,
) -> int:
    """Fetch and process one batch of updates, then return the next offset."""
    updates = messenger.get_updates(
        offset=offset,
        timeout=POLL_TIMEOUT,
        limit=POLL_LIMIT,
        allowed_updates=ALLOWED_UPDATES.copy(),
    )
    for update in updates:
        dispatcher.dispatch(update)
        update_id: Any = update.get("update_id")
        if isinstance(update_id, int):
            offset = update_id + 1
    return offset


def run_forever(messenger: Messenger, dispatcher: Dispatcher) -> None:
    """Continuously receive updates; retry after transient transport errors."""
    offset = 0
    print("Pizza bot is running. Press Ctrl+C to stop.", flush=True)
    while True:
        try:
            offset = poll_once(messenger, dispatcher, offset)
        except KeyboardInterrupt:
            raise
        except Exception as error:  # Keep the bot alive after temporary API failures.
            print(f"Polling error: {error}", flush=True)
            time.sleep(2)
