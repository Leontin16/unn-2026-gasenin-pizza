# Бот заказа пиццы

Telegram-бот для учебного чата. Пользователь отправляет `/start`, выбирает пиццу,
размер и напиток через inline-кнопки и получает итог заказа. Незавершённые заказы
хранятся в SQLite по Telegram `from.id` и переживают перезапуск процесса.

## Каталог

- Пицца: `margherita`, `pepperoni`, `four_cheese`, `hawaiian`, `napoletano`.
- Размер: `small`, `medium`, `large`.
- Напиток: `juice`, `mors`, `tea`, `cola`, `none`.

## Архитектура dispatcher — handlers

Каждый шаг диалога реализован отдельным обработчиком. У каждого класса есть два
метода: `can_handle(update)` определяет, относится ли update к этому шагу, а
`handle(update)` выполняет действие.

- `StartHandler` (`handlers/start.py`) — команда `/start` и показ меню пицц.
- `PizzaSelectionHandler` (`handlers/pizza.py`) — выбор пиццы.
- `SizeSelectionHandler` (`handlers/size.py`) — выбор размера.
- `DrinkSelectionHandler` (`handlers/drink.py`) — выбор напитка и итог заказа.
- `MessageFallbackHandler` — ответ на неизвестный текст.
- `CallbackFallbackHandler` — подтверждение неизвестного нажатия кнопки.

`Dispatcher` намеренно простой: он проходит по списку обработчиков и вызывает
`handle()` у первого, чей `can_handle()` вернул `True`. Никакой динамической
загрузки модулей, reflection, `importlib`, `inspect` или `pkgutil` нет.

Порядок обработчиков явно задан в `bot/handlers/__init__.py` в кортеже
`HANDLER_TYPES`. Обработчики конкретных шагов идут до fallback-обработчиков.
Чтобы добавить новый обработчик, создайте отдельный файл, импортируйте класс в
`bot/handlers/__init__.py` и добавьте его в `HANDLER_TYPES`. Диспетчер и точку
входа менять не требуется.

## Запуск локально (Ubuntu 24.04)

```bash
sudo apt update
sudo apt install -y python3 python3-venv make
python3 -m venv .venv
source .venv/bin/activate
make install-dev
```

Задайте переменные окружения (токен не записывайте в исходники):

```bash
read -rsp "Telegram token: " TELEGRAM_TOKEN
echo
export TELEGRAM_TOKEN
export TELEGRAM_BASE_URL="https://api.telegram.org"
export SQLITE_PATH="orders.sqlite3"
python -m bot
```

`TELEGRAM_TOKEN` обязателен. `TELEGRAM_BASE_URL` по умолчанию равен
`https://api.telegram.org`; в переменной указывается адрес без завершающего `/`.
`SQLITE_PATH` необязателен и по умолчанию равен `orders.sqlite3`.

## Проверки

```bash
make check
```

Проверки включают Ruff, Mypy и unittest. SQLite импортируется только в
`bot/sqlite3_storage.py`; остальные компоненты используют интерфейс `OrderStorage`.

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
использовать ветку `master`. GitHub Actions запускает проверки и публикует Docker-образ:

`ghcr.io/leontin16/unn-2026-gasenin-pizza:latest`

После первой публикации проверьте видимость пакета в GitHub Packages и при
необходимости сделайте его Public, чтобы тестирующая система могла скачать образ.
