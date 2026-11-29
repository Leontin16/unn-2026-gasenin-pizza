"""Application entry point."""

import os

from bot.dispatcher import Dispatcher
from bot.long_polling import run_forever
from bot.sqlite3_storage import SQLiteOrderStorage
from bot.telegram_messenger import TelegramMessenger


def main() -> None:
    token = os.environ.get("TELEGRAM_TOKEN", "")
    base_url = os.environ.get("TELEGRAM_BASE_URL", "https://api.telegram.org")
    database_path = os.environ.get("SQLITE_PATH", "orders.sqlite3")
    if not token:
        raise SystemExit("TELEGRAM_TOKEN environment variable is required")

    messenger = TelegramMessenger(token, base_url)
    storage = SQLiteOrderStorage(database_path)
    dispatcher = Dispatcher(messenger, storage)
    try:
        run_forever(messenger, dispatcher)
    except KeyboardInterrupt:
        print("\nPizza bot stopped.", flush=True)


if __name__ == "__main__":
    main()
