"""Tests that unfinished orders survive storage reinitialization."""

import tempfile
import unittest
from pathlib import Path

from bot.models import Order
from bot.sqlite3_storage import SQLiteOrderStorage


class SQLiteStorageTests(unittest.TestCase):
    def test_order_survives_new_storage_instance(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database = str(Path(directory) / "orders.sqlite3")
            first_storage = SQLiteOrderStorage(database)
            expected = Order(
                user_id=123,
                step="drink",
                pizza="Маргарита",
                size="Средняя",
            )
            first_storage.save_order(expected)

            second_storage = SQLiteOrderStorage(database)
            self.assertEqual(second_storage.get_order(123), expected)

    def test_delete_removes_order(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            storage = SQLiteOrderStorage(str(Path(directory) / "orders.sqlite3"))
            storage.save_order(Order(user_id=123, step="pizza"))
            storage.delete_order(123)
            self.assertIsNone(storage.get_order(123))


if __name__ == "__main__":
    unittest.main()
