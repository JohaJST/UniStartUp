"""Ежедневная копия БД: создаёт зашифрованный архив, чистит старые и шлёт админам в Telegram."""

import sys

from django.core.management.base import BaseCommand, CommandError

from tgbot import backup
from tgbot.api import TelegramAPI, TelegramError
from tgbot.bot import Bot


class Command(BaseCommand):
    help = "Резервная копия БД -> BACKUP_DIR (ротация) -> админам в Telegram"

    def add_arguments(self, parser):
        parser.add_argument("--no-send", action="store_true", help="только локальная копия, без Telegram")

    def handle(self, *args, **opts):
        api = None
        if not opts["no_send"]:
            try:
                api = TelegramAPI()
            except TelegramError as exc:
                raise CommandError(str(exc)) from None
        try:
            path = backup.build_backup()
        except Exception as exc:  # noqa: BLE001
            if api:
                for admin in Bot(api).active_admins():
                    Bot(api)._say(admin.chat_id, f"⚠️ Ежедневная копия БД не создана: {type(exc).__name__}. Смотрите лог сервера.")
            raise CommandError(f"Копия не создана: {exc}") from None
        removed = backup.rotate()
        self.stdout.write(f"Копия: {path} ({backup.human_size(path.stat().st_size)}), удалено старых: {removed}")
        if api:
            chats = [a.chat_id for a in Bot(api).active_admins()]
            if not chats:
                self.stderr.write("Нет админов в Telegram (войдите в боте командой /login)")
                sys.exit(2)
            delivered = backup.send_backup(api, chats, path, "Ежедневная копия БД")
            self.stdout.write(f"Отправлено чатов: {delivered}/{len(chats)}")
            if not delivered:
                raise CommandError("Копию не удалось отправить ни в один чат")
