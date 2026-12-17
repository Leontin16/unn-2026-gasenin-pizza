# Бот заказа пиццы

Telegram-бот для учебного чата. Пользователь отправляет `/start`, выбирает пиццу,
размер и напиток через inline-кнопки и получает итог заказа. Незавершённые заказы
хранятся в SQLite по Telegram `from.id` и переживают перезапуск процесса.

## Каталог

- Пицца: `margherita`, `pepperoni`, `four_cheese`, `hawaiian`, `napoletano`.
- Размер: `small`, `medium`, `large`.
- Напиток: `juice`, `mors`, `tea`, `cola`, `none`.

Callback data — короткие ключи каталога; итог использует те же отображаемые подписи,
что и кнопки. На каждый корректный callback выполняются один `deleteMessage`, один
`sendMessage` и один `answerCallbackQuery`.

## Архитектура dispatcher — handlers

`Dispatcher` не содержит бизнес-логику сценариев. При создании он автоматически
находит все конкретные классы-наследники `BaseHandler` в каталоге `bot/handlers/`,
создаёт их и сортирует по `priority` (по убыванию). При поступлении update диспетчер
передаёт его первому обработчику, для которого `can_handle(update)` возвращает `True`.
После этого остальные обработчики не вызываются.

Сейчас сценарий разделён на три обработчика:

- `StartHandler` — команда `/start` и показ каталога пиццы;
- `OrderCallbackHandler` — выбор пиццы, размера и напитка;
- `MessageFallbackHandler` — ответ на неизвестное текстовое сообщение.

### Добавление нового обработчика

Создайте новый файл в `bot/handlers/`, например `help_handler.py`, и добавьте в него
класс-наследник `BaseHandler`:

```python
from typing import Any

from bot.handlers.base import BaseHandler


class HelpHandler(BaseHandler):
    priority = 10

    def can_handle(self, update: dict[str, Any]) -> bool:
        message = update.get("message")
        return isinstance(message, dict) and message.get("text") == "/help"

    def handle(self, update: dict[str, Any]) -> None:
        message = update.get("message")
        if not isinstance(message, dict):
            return
        chat = message.get("chat")
        if not isinstance(chat, dict):
            return
        chat_id = chat.get("id")
        if isinstance(chat_id, int):
            self.messenger.send_message(chat_id, "Справка по командам бота.")
```

На этом подключение завершено: не нужно редактировать `dispatcher.py`, `__main__.py`
или список регистрации. `priority` задаёт порядок проверки; например, специальные
команды должны иметь приоритет выше `MessageFallbackHandler` (`priority = -100`).
Каждый обработчик должен принимать только те update, которые он действительно
обрабатывает.

## Запуск локально (Ubuntu 24.04)

```bash
sudo apt update
sudo apt install -y python3 python3-venv make
cd unn-2026-gasenin-pizza
make install
```

Задайте переменные окружения (токен не записывайте в исходники):

```bash
read -rsp "Telegram token: " TELEGRAM_TOKEN
echo
export TELEGRAM_TOKEN
export TELEGRAM_BASE_URL="https://api.telegram.org"
export SQLITE_PATH="orders.sqlite3"
python3 -m bot
```

`TELEGRAM_TOKEN` обязателен. `TELEGRAM_BASE_URL` по умолчанию равен
`https://api.telegram.org`; в переменной указывается адрес без завершающего `/`.
`SQLITE_PATH` необязателен и по умолчанию равен `orders.sqlite3`.

## Проверки

```bash
make check
```

SQLite импортируется только в `bot/sqlite3_storage.py`. В остальных компонентах
используется интерфейс `OrderStorage`.

## Docker

Сборка:

```bash
docker build -t pizza-order-bot .
```

Запуск с постоянным SQLite volume:

```bash
docker volume create pizza-orders
docker run --rm -it \
  -e TELEGRAM_TOKEN="$TELEGRAM_TOKEN" \
  -e TELEGRAM_BASE_URL="${TELEGRAM_BASE_URL:-https://api.telegram.org}" \
  -v pizza-orders:/data \
  pizza-order-bot
```

В контейнере база по умолчанию находится в `/data/orders.sqlite3`. Не запускайте
одновременно два экземпляра с одним токеном: оба будут вызывать `getUpdates`.

## GitHub и GHCR

Репозиторий предполагается назвать `unn-2026-gasenin-pizza`, сделать публичным и
использовать ветку `master`. GitHub Actions запускает Ruff, Mypy и unittest, а
после успешных проверок публикует Docker-образ:

`ghcr.io/leontin16/unn-2026-gasenin-pizza:latest`

После первой публикации проверьте видимость пакета в GitHub Packages и сделайте его
Public, чтобы тестирующая система могла скачать образ без авторизации.
