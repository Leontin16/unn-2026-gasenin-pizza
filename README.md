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
