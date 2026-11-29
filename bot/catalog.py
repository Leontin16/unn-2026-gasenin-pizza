"""Button callback values and their visible labels."""

PIZZAS = {
    "margherita": "Маргарита",
    "pepperoni": "Пепперони",
    "four_cheese": "Четыре сыра",
    "hawaiian": "Гавайская",
    "napoletano": "Неаполитано",
}

SIZES = {
    "small": "Маленькая",
    "medium": "Средняя",
    "large": "Большая",
}

DRINKS = {
    "juice": "Сок",
    "mors": "Морс",
    "tea": "Чай",
    "cola": "Кола",
    "none": "Без напитка",
}

ALLOWED_UPDATES = ["message", "callback_query"]


def inline_keyboard(options: dict[str, str]) -> dict[str, list[list[dict[str, str]]]]:
    """Build an inline keyboard with one catalog item per row."""
    return {
        "inline_keyboard": [
            [{"text": label, "callback_data": callback_data}]
            for callback_data, label in options.items()
        ]
    }
