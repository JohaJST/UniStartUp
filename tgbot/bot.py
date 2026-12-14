"""
Логика бота: вход суперпользователя, уведомления о заявках, экспорт и бэкап БД.

Режим — long polling (команда run_telegram_bot), см. docs/DEPLOY.md §6: боту не нужен публичный
адрес, секрет вебхука и правки nginx/CSP. Запускать нужно ровно один экземпляр.
"""

import csv
import io
import logging
import time
from datetime import datetime, timedelta
from html import escape

from django.contrib.auth import authenticate

from core.models import Lead
from src.throttle import hit
from tgbot import backup
from tgbot.api import TelegramError
from tgbot.models import LeadNotification, TelegramAdmin

logger = logging.getLogger("tgbot")

LOGIN_TTL = 300                 # на ввод логина и пароля даётся 5 минут
LOGIN_ATTEMPTS = 5              # попыток входа с одного чата за 15 минут
LOGIN_USER_ATTEMPTS = 10        # и на одно имя пользователя (с любых чатов)
LOGIN_WINDOW = 900
NOTIFY_MAX_AGE = timedelta(days=1)   # старые заявки при первом запуске не рассылаем

COMMANDS = [
    ("login", "Войти (логин и пароль суперпользователя)"),
    ("logout", "Выйти"),
    ("leads", "Последние заявки"),
    ("leads_csv", "Все заявки файлом CSV"),
    ("export", "Скачать копию БД"),
    ("help", "Справка"),
]

HELP = (
    "Команды:\n/leads — последние заявки\n/leads_csv — все заявки в CSV\n"
    "/export — зашифрованная копия БД\n/logout — выйти"
)


def _csv_safe(value):
    """Защита от формул в Excel: ячейка не должна начинаться с = + - @."""
    value = "" if value is None else str(value)
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


def lead_text(lead):
    status = "✅ Обработана" if lead.is_processed else "🆕 Новая заявка"
    return (
        f"{status} #{lead.pk}\n"
        f"👤 {escape(lead.name)}\n"
        f"📞 {escape(lead.phone)}\n"
        f"🎯 Трек: {escape(lead.track or '—')}\n"
        f"🕒 {lead.created_at:%d.%m.%Y %H:%M}"
    )


def lead_keyboard(lead):
    done = "↩️ Вернуть в новые" if lead.is_processed else "✅ Обработана"
    return {"inline_keyboard": [[
        {"text": "📞 Позвонить", "callback_data": f"call:{lead.pk}"},
        {"text": done, "callback_data": f"done:{lead.pk}"},
    ]]}


class Bot:
    def __init__(self, api):
        self.api = api
        self.states = {}  # chat_id -> {"step", "username", "ts"}; бот работает одним процессом

    # ------------------------------------------------------------------ доступ

    def get_admin(self, chat_id):
        """Привязка чата, если пользователь ещё активный суперпользователь; иначе доступ отзывается."""
        link = TelegramAdmin.objects.select_related("user").filter(chat_id=chat_id).first()
        if not link:
            return None
        user = link.user
        if not (user.is_active and user.is_superuser):
            link.delete()
            logger.info("access revoked chat=%s", chat_id)
            self._say(chat_id, "Доступ отозван: пользователь отключён или больше не суперпользователь.")
            return None
        return link

    def active_admins(self):
        return [a for a in TelegramAdmin.objects.select_related("user") if self.get_admin(a.chat_id)]

    def _say(self, chat_id, text, markup=None):
        try:
            return self.api.send_message(chat_id, text, markup)
        except TelegramError as exc:
            logger.warning("send failed chat=%s code=%s", chat_id, exc.code)
            if exc.code == 403:  # пользователь заблокировал бота
                TelegramAdmin.objects.filter(chat_id=chat_id).delete()
            return None

    # ------------------------------------------------------------------ обновления

    def handle_update(self, update):
        if "message" in update:
            self.handle_message(update["message"])
        elif "callback_query" in update:
            self.handle_callback(update["callback_query"])

    def handle_message(self, msg):
        chat = msg.get("chat", {})
        if chat.get("type") != "private":
            return  # только личные чаты: в группе пароль увидели бы все
        chat_id = chat["id"]
        text = (msg.get("text") or "").strip()
        state = self.states.get(chat_id)
        if state and time.time() - state["ts"] > LOGIN_TTL:
            self.states.pop(chat_id, None)
            state = None

        command = text.split()[0].split("@")[0].lower() if text.startswith("/") else None
        if command == "/cancel":
            self.states.pop(chat_id, None)
            return self._say(chat_id, "Отменено.")
        if state and command is None:
            return self._login_step(chat_id, msg, text, state)
        if command in ("/start", "/help"):
            return self._say(chat_id, "UniGo: бот для админов. Войдите: /login\n\n" + HELP)
        if command == "/login":
            return self._login_start(chat_id)
        if not self.get_admin(chat_id):
            return self._say(chat_id, "Сначала войдите: /login") if command else None
        handler = {"/logout": self.cmd_logout, "/leads": self.cmd_leads, "/leads_csv": self.cmd_leads_csv,
                   "/export": self.cmd_export}.get(command)
        if handler:
            return handler(chat_id)
        return self._say(chat_id, HELP)

    # ------------------------------------------------------------------ вход

    def _login_start(self, chat_id):
        if self.get_admin(chat_id):
            return self._say(chat_id, "Вы уже вошли. Выйти: /logout")
        self.states[chat_id] = {"step": "username", "ts": time.time()}
        return self._say(chat_id, "Введите username суперпользователя (отмена: /cancel).")

    def _login_step(self, chat_id, msg, text, state):
        if state["step"] == "username":
            self.states[chat_id] = {"step": "password", "username": text[:150], "ts": time.time()}
            return self._say(chat_id, "Теперь пароль. Сообщение с ним я сразу удалю.")
        # Шаг пароля: первым делом удаляем сообщение, чтобы пароль не лежал в истории чата.
        self.states.pop(chat_id, None)
        try:
            self.api.delete_message(chat_id, msg["message_id"])
        except TelegramError:
            self._say(chat_id, "⚠️ Не смог удалить сообщение с паролем, удалите его вручную.")
        username = state["username"]
        if not (hit("tg-login-chat", chat_id, LOGIN_ATTEMPTS, LOGIN_WINDOW)
                and hit("tg-login-user", username.lower(), LOGIN_USER_ATTEMPTS, LOGIN_WINDOW)):
            logger.warning("login throttled chat=%s", chat_id)
            return self._say(chat_id, "Слишком много попыток. Подождите 15 минут.")
        user = authenticate(username=username, password=text)  # inactive-пользователей backend отсекает сам
        if user is None or not user.is_superuser:
            logger.warning("login failed chat=%s", chat_id)
            return self._say(chat_id, "Неверный логин или пароль, либо это не суперпользователь. /login — ещё раз.")
        TelegramAdmin.objects.update_or_create(
            chat_id=chat_id,
            defaults={"user": user, "tg_username": (msg.get("from") or {}).get("username", "")[:64]},
        )
        logger.info("login ok chat=%s user_id=%s", chat_id, user.pk)
        return self._say(chat_id, f"Готово, вы вошли как {escape(user.get_username())}.\n\n" + HELP)

    def cmd_logout(self, chat_id):
        TelegramAdmin.objects.filter(chat_id=chat_id).delete()
        return self._say(chat_id, "Вы вышли. Уведомления отключены.")

    # ------------------------------------------------------------------ заявки

    def cmd_leads(self, chat_id):
        leads = list(Lead.objects.order_by("-created_at", "-pk")[:10])
        if not leads:
            return self._say(chat_id, "Заявок пока нет.")
        for lead in reversed(leads):
            self._say(chat_id, lead_text(lead), lead_keyboard(lead))

    def cmd_leads_csv(self, chat_id):
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["id", "created_at", "name", "phone", "track", "processed"])
        for lead in Lead.objects.order_by("pk").iterator():
            writer.writerow([lead.pk, f"{lead.created_at:%Y-%m-%d %H:%M}", _csv_safe(lead.name), lead.phone,
                             _csv_safe(lead.track), int(lead.is_processed)])
        content = ("﻿" + buf.getvalue()).encode("utf-8")  # BOM: Excel откроет кириллицу
        self._send_file(chat_id, f"leads-{datetime.now():%Y%m%d-%H%M}.csv", content, "📋 Все заявки")

    def _send_file(self, chat_id, name, content, caption):
        try:
            self.api.send_document(chat_id, name, content, caption)
        except TelegramError as exc:
            logger.warning("send file failed chat=%s code=%s", chat_id, exc.code)
            self._say(chat_id, "Не удалось отправить файл.")

    def notify_new_leads(self):
        """Рассылает ещё не отправленные заявки всем админам. Вызывается циклом бота."""
        since = datetime.now() - NOTIFY_MAX_AGE
        new = list(Lead.objects.filter(telegram_notification__isnull=True, created_at__gte=since).order_by("pk")[:20])
        if not new:
            return 0
        admins = self.active_admins()
        if not admins:
            return 0
        sent = 0
        for lead in new:
            ok = False
            for admin in admins:
                if self._say(admin.chat_id, lead_text(lead), lead_keyboard(lead)):
                    ok = True
            if ok:  # хоть кому-то дошло; иначе повторим на следующем круге
                LeadNotification.objects.get_or_create(lead=lead)
                sent += 1
        return sent

    # ------------------------------------------------------------------ кнопки

    def handle_callback(self, cb):
        chat_id = (cb.get("message") or {}).get("chat", {}).get("id")
        message_id = (cb.get("message") or {}).get("message_id")
        cb_id = cb["id"]
        if chat_id is None or not self.get_admin(chat_id):
            return self._answer(cb_id, "Нет доступа. /login")
        action, _, raw = (cb.get("data") or "").partition(":")
        if not raw.isdigit() or action not in ("call", "done"):
            return self._answer(cb_id)
        lead = Lead.objects.filter(pk=int(raw)).first()
        if not lead:
            return self._answer(cb_id, "Заявка удалена")
        if action == "call":
            # tel: в inline-кнопках Telegram не поддерживает, поэтому шлём контакт: на телефоне
            # карточка и номер в тексте открывают звонок в одно касание.
            try:
                self.api.send_contact(chat_id, lead.phone, lead.name)
            except TelegramError as exc:
                logger.warning("send_contact failed code=%s", exc.code)
                return self._answer(cb_id, "Не удалось отправить контакт")
            return self._answer(cb_id, "Контакт отправлен — нажмите на него, чтобы позвонить")
        lead.is_processed = not lead.is_processed
        lead.save(update_fields=["is_processed"])
        try:
            self.api.edit_message_text(chat_id, message_id, lead_text(lead), lead_keyboard(lead))
        except TelegramError:
            pass
        return self._answer(cb_id, "Готово")

    def _answer(self, cb_id, text=""):
        try:
            self.api.answer_callback(cb_id, text)
        except TelegramError:
            pass

    # ------------------------------------------------------------------ экспорт БД

    def cmd_export(self, chat_id):
        self._say(chat_id, "Готовлю копию БД, это может занять минуту…")
        try:
            path = backup.build_backup()
            backup.rotate()
        except backup.BackupError as exc:
            return self._say(chat_id, f"⚠️ Копия не создана: {escape(str(exc))}")
        except Exception as exc:  # noqa: BLE001
            logger.exception("export failed")
            return self._say(chat_id, f"⚠️ Копия не создана ({type(exc).__name__}), подробности в логе сервера.")
        if not backup.send_backup(self.api, [chat_id], path, "Экспорт БД"):
            self._say(chat_id, "Не удалось отправить файл.")
