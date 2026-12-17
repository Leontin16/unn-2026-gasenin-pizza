"""Domain models for unfinished orders."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    user_id: int
    step: str
    pizza: str | None = None
    size: str | None = None
    drink: str | None = None
