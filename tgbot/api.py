"""Тонкая обёртка над Telegram Bot API. Токен нигде не попадает в сообщения об ошибках и логи."""

import json

import requests
from django.conf import settings

API_URL = "https://api.telegram.org/bot{token}/{method}"


class TelegramError(Exception):
    """Ошибка Bot API или сети. В тексте нет токена и адреса запроса."""

    def __init__(self, message, code=None):
        super().__init__(message)
        self.code = code


class TelegramAPI:
    def __init__(self, token=None):
        self.token = token if token is not None else settings.TELEGRAM_BOT_TOKEN
        if not self.token:
            raise TelegramError("DJANGO_TELEGRAM_BOT_TOKEN не задан")

    def call(self, method, params=None, files=None, timeout=15):
        url = API_URL.format(token=self.token, method=method)
        try:
            if files:
                # В multipart значения — строки; вложенные структуры отправляем как JSON.
                data = {k: v if isinstance(v, (str, int)) else json.dumps(v) for k, v in (params or {}).items()}
                response = requests.post(url, data=data, files=files, timeout=timeout)
            else:
                response = requests.post(url, json=params or {}, timeout=timeout)
        except requests.RequestException as exc:
            # str(exc) содержит адрес с токеном — отдаём только тип ошибки.
            raise TelegramError(f"сеть: {type(exc).__name__}") from None
        try:
            payload = response.json()
        except ValueError:
            raise TelegramError(f"ответ не JSON, HTTP {response.status_code}", response.status_code) from None
        if not payload.get("ok"):
            raise TelegramError(str(payload.get("description", "ошибка"))[:200], payload.get("error_code"))
        return payload.get("result")

    # --- методы, которые нужны боту ---

    def get_me(self):
        return self.call("getMe")

    def delete_webhook(self):
        return self.call("deleteWebhook")

    def set_my_commands(self, commands):
        return self.call("setMyCommands", {"commands": [{"command": c, "description": d} for c, d in commands]})

    def get_updates(self, offset=None, timeout=10):
        params = {"timeout": timeout, "allowed_updates": ["message", "callback_query"]}
        if offset is not None:
            params["offset"] = offset
        return self.call("getUpdates", params, timeout=timeout + 15)

    def send_message(self, chat_id, text, reply_markup=None):
        params = {"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}
        if reply_markup:
            params["reply_markup"] = reply_markup
        return self.call("sendMessage", params)

    def edit_message_text(self, chat_id, message_id, text, reply_markup=None):
        params = {"chat_id": chat_id, "message_id": message_id, "text": text, "parse_mode": "HTML"}
        if reply_markup is not None:
            params["reply_markup"] = reply_markup
        return self.call("editMessageText", params)

    def delete_message(self, chat_id, message_id):
        return self.call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})

    def answer_callback(self, callback_id, text=""):
        return self.call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text})

    def send_contact(self, chat_id, phone, first_name):
        return self.call("sendContact", {"chat_id": chat_id, "phone_number": phone, "first_name": first_name[:60] or "Заявка"})

    def send_document(self, chat_id, filename, content, caption=""):
        return self.call(
            "sendDocument",
            {"chat_id": chat_id, "caption": caption, "parse_mode": "HTML"},
            files={"document": (filename, content)},
            timeout=300,
        )
