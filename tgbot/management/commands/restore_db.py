"""Восстановление БД из копии бота: python manage.py restore_db файл.zip"""

import getpass
import tempfile

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from tgbot import backup, restore


class Command(BaseCommand):
    help = "Восстановить БД из копии (zip из бота, .sqlite3, .dump или .json). ЗАМЕНЯЕТ текущие данные."

    def add_arguments(self, parser):
        parser.add_argument("file", help="архив или файл копии")
        parser.add_argument("--yes", action="store_true", help="не спрашивать подтверждение")
        parser.add_argument("--skip-safety-backup", action="store_true",
                            help="не делать копию текущей БД перед заменой (не рекомендуется)")

    def handle(self, *args, **opts):
        password = settings.TELEGRAM_BACKUP_PASSWORD
        with tempfile.TemporaryDirectory(prefix="unigo-restore-") as tmp:
            try:
                if not password and self._is_zip(opts["file"]):
                    password = getpass.getpass("Пароль архива: ")
                path = restore.unpack(opts["file"], tmp, password)
                kind = restore.detect_format(path)
            except restore.RestoreError as exc:
                raise CommandError(str(exc)) from None

            name = connection.settings_dict["NAME"]
            self.stdout.write(f"Копия: формат {kind}. Текущая БД: {connection.vendor}, {name}.")
            self.stdout.write(self.style.WARNING("ВСЕ текущие данные (в том числе заявки и пользователи) будут заменены. "
                                                 "Остановите сайт и бота перед восстановлением."))
            if not opts["yes"]:
                if input("Введите yes, чтобы продолжить: ").strip().lower() != "yes":
                    raise CommandError("Отменено")

            if not opts["skip_safety_backup"]:
                try:
                    safety = backup.build_backup()
                except backup.BackupError as exc:
                    raise CommandError(f"Не получилось сохранить текущую БД перед заменой: {exc}. "
                                       "Задайте DJANGO_TELEGRAM_BACKUP_PASSWORD или используйте --skip-safety-backup") from None
                self.stdout.write(f"Текущая БД сохранена: {safety}")
            try:
                restore.restore(path, kind)
            except restore.RestoreError as exc:
                raise CommandError(str(exc)) from None
        call_command("migrate", interactive=False, verbosity=0)  # если копия старее кода
        self.stdout.write(self.style.SUCCESS("Готово. Запустите сайт и бота и проверьте данные."))

    @staticmethod
    def _is_zip(path):
        import pyzipper
        try:
            return pyzipper.is_zipfile(path)
        except OSError:
            return False
