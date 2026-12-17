"""HTTP implementation of the Telegram Bot API transport."""

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class TelegramAPIError(RuntimeError):
    """Raised when the Telegram Bot API returns an error."""


class TelegramMessenger:
    """Send Telegram Bot API requests using only the Python standard library."""

    def __init__(self, token: str, base_url: str) -> None:
        if not token:
            raise ValueError("TELEGRAM_TOKEN is required")
        if not base_url.startswith(("http://", "https://")):
            raise ValueError("TELEGRAM_BASE_URL must be an HTTP(S) URL")
        self.api_url = f"{base_url.rstrip('/')}/bot{token}"

    def _request(
        self,
        method: str,
        params: dict[str, str | int] | None = None,
        body: dict[str, Any] | None = None,
        timeout: int = 40,
    ) -> Any:
        url = f"{self.api_url}/{method}"
        if params:
            url = f"{url}?{urlencode(params)}"

        data = (
            None
            if body is None
            else json.dumps(body, ensure_ascii=False).encode("utf-8")
        )
        headers = {} if data is None else {"Content-Type": "application/json"}
        request = Request(url, data=data, headers=headers)
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError) as error:
            raise TelegramAPIError(f"Telegram request failed: {error}") from error

        if not isinstance(payload, dict):
            raise TelegramAPIError("Telegram API returned a non-object response")
        if not payload.get("ok"):
            description = payload.get("description", "Unknown Telegram API error")
            raise TelegramAPIError(str(description))
        return payload.get("result")

    def get_updates(
        self,
        offset: int,
        timeout: int,
        limit: int,
        allowed_updates: list[str],
    ) -> list[dict[str, Any]]:
        params: dict[str, str | int] = {
            "offset": offset,
            "timeout": timeout,
            "limit": limit,
            "allowed_updates": json.dumps(allowed_updates, separators=(",", ":")),
        }
        result = self._request("getUpdates", params=params, timeout=timeout + 10)
        return result if isinstance(result, list) else []

    def send_message(
        self,
        chat_id: int,
        text: str,
        reply_markup: dict[str, Any] | None = None,
    ) -> None:
        body: dict[str, Any] = {"chat_id": chat_id, "text": text}
        if reply_markup is not None:
            body["reply_markup"] = reply_markup
        self._request("sendMessage", body=body)

    def delete_message(self, chat_id: int, message_id: int) -> None:
        self._request(
            "deleteMessage",
            body={"chat_id": chat_id, "message_id": message_id},
        )

    def answer_callback_query(self, callback_query_id: str) -> None:
        self._request(
            "answerCallbackQuery",
            body={"callback_query_id": callback_query_id},
        )
