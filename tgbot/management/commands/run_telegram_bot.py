"""Запуск бота (long polling). Работает под systemd как постоянный сервис, один экземпляр."""

import logging
import signal
import time

from django.core.management.base import BaseCommand, CommandError
from django.db import close_old_connections

from tgbot.api import TelegramAPI, TelegramError
from tgbot.bot import COMMANDS, Bot

logger = logging.getLogger("tgbot")
POLL_TIMEOUT = 10  # сек.: и есть задержка уведомления о заявке в худшем случае


class Command(BaseCommand):
    help = "Telegram-бот для админов: вход, уведомления о заявках, экспорт БД"

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true", help="один круг опроса и выход (для проверки)")

    def handle(self, *args, **opts):
        try:
            api = TelegramAPI()
            me = api.get_me()
            api.delete_webhook()  # polling и вебхук одновременно не работают
            api.set_my_commands(COMMANDS)
        except TelegramError as exc:
            raise CommandError(f"Не удалось подключиться к Telegram: {exc}") from None
        self.stdout.write(f"Бот @{me.get('username')} запущен")
        stop = {"flag": False}

        def _stop(*_):
            stop["flag"] = True

        signal.signal(signal.SIGTERM, _stop)
        signal.signal(signal.SIGINT, _stop)

        bot, offset, failures = Bot(api), None, 0
        while not stop["flag"]:
            try:
                close_old_connections()
                for update in api.get_updates(offset, POLL_TIMEOUT):
                    offset = update["update_id"] + 1  # сдвигаем всегда: «ядовитое» сообщение не зациклит бота
                    try:
                        bot.handle_update(update)
                    except Exception:  # noqa: BLE001
                        logger.exception("update failed")
                bot.notify_new_leads()
                failures = 0
            except Exception as exc:  # noqa: BLE001 — сеть/БД упали: ждём и пробуем снова
                failures += 1
                logger.warning("poll failed (%s), retry %s", type(exc).__name__, failures)
                time.sleep(min(2 ** failures, 60))
            if opts["once"]:
                break
