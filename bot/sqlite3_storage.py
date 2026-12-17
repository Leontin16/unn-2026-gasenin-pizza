"""SQLite implementation of the order storage interface."""

import sqlite3
from contextlib import closing
from pathlib import Path

from bot.models import Order


class SQLiteOrderStorage:
    """Persist unfinished orders in a local SQLite database."""

    def __init__(self, database_path: str) -> None:
        self.database_path = database_path
        parent = Path(database_path).parent
        if str(parent) not in {".", ""}:
            parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS orders (
                        user_id INTEGER PRIMARY KEY,
                        step TEXT NOT NULL,
                        pizza TEXT,
                        size TEXT,
                        drink TEXT
                    )
                    """
                )

    def get_order(self, user_id: int) -> Order | None:
        with closing(sqlite3.connect(self.database_path)) as connection:
            row = connection.execute(
                "SELECT user_id, step, pizza, size, drink "
                "FROM orders WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        if row is None:
            return None
        return Order(
            user_id=row[0],
            step=row[1],
            pizza=row[2],
            size=row[3],
            drink=row[4],
        )

    def save_order(self, order: Order) -> None:
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                connection.execute(
                    """
                    INSERT INTO orders (user_id, step, pizza, size, drink)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(user_id) DO UPDATE SET
                        step = excluded.step,
                        pizza = excluded.pizza,
                        size = excluded.size,
                        drink = excluded.drink
                    """,
                    (order.user_id, order.step, order.pizza, order.size, order.drink),
                )

    def delete_order(self, user_id: int) -> None:
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                connection.execute("DELETE FROM orders WHERE user_id = ?", (user_id,))
