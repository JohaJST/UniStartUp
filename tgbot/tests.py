"""Бот и бэкап: Telegram API заменён заглушкой, сеть не используется."""

import io
import shutil
import sqlite3
import tempfile
import zipfile
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

import pyzipper
import requests
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from core.models import Lead
from tgbot import backup
from tgbot.api import TelegramAPI, TelegramError
from tgbot.bot import Bot
from tgbot.models import LeadNotification, TelegramAdmin

PASSWORD = "correct-horse-battery"
BACKUP_PASSWORD = "zip-password-123456"


class FakeAPI:
    def __init__(self):
        self.calls = []
        self.fail = {}  # метод -> TelegramError

    def __getattr__(self, name):
        def method(*args, **kwargs):
            self.calls.append((name, args, kwargs))
            if name in self.fail:
                raise self.fail[name]
            return {"message_id": 1}
        return method

    def of(self, name):
        return [c for c in self.calls if c[0] == name]

    def texts(self, chat_id=None):
        return [c[1][1] for c in self.of("send_message") if chat_id is None or c[1][0] == chat_id]


def msg(chat_id, text, mid=1, chat_type="private"):
    return {"update_id": 1, "message": {"message_id": mid, "chat": {"id": chat_id, "type": chat_type},
                                        "from": {"username": "ali"}, "text": text}}


def cb(chat_id, data, mid=5):
    return {"update_id": 2, "callback_query": {"id": "cb1", "data": data, "message": {"message_id": mid, "chat": {"id": chat_id}}}}


class BotCase(TestCase):
    def setUp(self):
        cache.clear()
        self.api = FakeAPI()
        self.bot = Bot(self.api)
        User = get_user_model()
        self.admin = User.objects.create_superuser("boss", "b@x.uz", PASSWORD)
        self.staff = User.objects.create_user("staff", "s@x.uz", PASSWORD, is_staff=True)

    def login(self, chat=100, user="boss", password=PASSWORD):
        for text in ("/login", user, password):
            self.bot.handle_update(msg(chat, text))

    def make_lead(self, **kw):
        data = {"name": "Javohir", "phone": "+998901234567", "track": "Turin"}
        data.update(kw)
        return Lead.objects.create(**data)


class LoginTests(BotCase):
    def test_superuser_logs_in_and_password_message_deleted(self):
        self.login()
        self.assertTrue(TelegramAdmin.objects.filter(chat_id=100, user=self.admin).exists())
        deleted = self.api.of("delete_message")
        self.assertEqual(len(deleted), 1)
        self.assertEqual(deleted[0][1], (100, 1))
        self.assertIn("вы вошли", self.api.texts()[-1])

    def test_wrong_password_and_non_superuser_rejected(self):
        self.login(password="nope")
        self.login(chat=101, user="staff")
        self.assertFalse(TelegramAdmin.objects.exists())
        self.assertIn("Неверный логин", self.api.texts(100)[-1])
        self.assertIn("Неверный логин", self.api.texts(101)[-1])

    def test_inactive_superuser_rejected(self):
        self.admin.is_active = False
        self.admin.save()
        self.login()
        self.assertFalse(TelegramAdmin.objects.exists())

    def test_bruteforce_limit(self):
        for _ in range(5):
            self.login(password="bad")
        self.login()  # верный пароль после 5 попыток уже не пускает
        self.assertFalse(TelegramAdmin.objects.exists())
        self.assertIn("Слишком много", self.api.texts()[-1])

    def test_group_chats_ignored(self):
        self.bot.handle_update(msg(-5, "/login", chat_type="supergroup"))
        self.assertEqual(self.api.calls, [])

    def test_commands_need_login(self):
        self.make_lead()
        self.bot.handle_update(msg(100, "/leads"))
        self.bot.handle_update(msg(100, "/export"))
        self.assertEqual(self.api.of("send_document"), [])
        self.assertIn("/login", self.api.texts()[-1])
        self.bot.handle_update(cb(100, "call:1"))
        self.assertEqual(self.api.of("send_contact"), [])

    def test_logout(self):
        self.login()
        self.bot.handle_update(msg(100, "/logout"))
        self.assertFalse(TelegramAdmin.objects.exists())

    def test_access_revoked_when_user_disabled_or_demoted(self):
        self.login()
        self.admin.is_active = False
        self.admin.save()
        self.bot.handle_update(msg(100, "/leads"))
        self.assertFalse(TelegramAdmin.objects.exists())
        self.assertTrue(any("Доступ отозван" in t for t in self.api.texts()))
        self.admin.is_active = True
        self.admin.is_superuser = False
        self.admin.save()
        self.login()
        self.assertFalse(TelegramAdmin.objects.exists())

    def test_login_state_expires(self):
        self.bot.handle_update(msg(100, "/login"))
        self.bot.states[100]["ts"] -= 400
        self.bot.handle_update(msg(100, "boss"))  # состояние истекло: обычный текст игнорируется
        self.assertNotIn(100, self.bot.states)


class LeadTests(BotCase):
    def test_new_lead_notified_once_with_buttons(self):
        self.login()
        lead = self.make_lead(name="<b>Eve</b>")
        self.assertEqual(self.bot.notify_new_leads(), 1)
        self.assertEqual(self.bot.notify_new_leads(), 0)
        _, args, _ = self.api.of("send_message")[-1]
        chat, text, markup = args
        self.assertEqual(chat, 100)
        self.assertIn("+998901234567", text)
        self.assertIn("&lt;b&gt;Eve", text)  # HTML из заявки экранируется
        data = [b["callback_data"] for b in markup["inline_keyboard"][0]]
        self.assertEqual(data, [f"call:{lead.pk}", f"done:{lead.pk}"])
        self.assertTrue(LeadNotification.objects.filter(lead=lead).exists())

    def test_no_admins_keeps_lead_pending_and_old_leads_skipped(self):
        fresh = self.make_lead()
        old = self.make_lead(phone="+998900000001")
        Lead.objects.filter(pk=old.pk).update(created_at=datetime.now() - timedelta(days=3))
        self.assertEqual(self.bot.notify_new_leads(), 0)
        self.login()
        self.assertEqual(self.bot.notify_new_leads(), 1)
        self.assertTrue(LeadNotification.objects.filter(lead=fresh).exists())
        self.assertFalse(LeadNotification.objects.filter(lead=old).exists())

    def test_send_failure_retries_and_blocked_bot_unlinks(self):
        self.login()
        self.make_lead()
        self.api.fail["send_message"] = TelegramError("down", 500)
        self.assertEqual(self.bot.notify_new_leads(), 0)
        self.assertFalse(LeadNotification.objects.exists())
        self.api.fail["send_message"] = TelegramError("blocked", 403)
        self.bot.notify_new_leads()
        self.assertFalse(TelegramAdmin.objects.exists())

    def test_call_button_sends_contact(self):
        self.login()
        lead = self.make_lead()
        self.bot.handle_update(cb(100, f"call:{lead.pk}"))
        self.assertEqual(self.api.of("send_contact")[0][1], (100, "+998901234567", "Javohir"))

    def test_done_button_toggles_and_edits_message(self):
        self.login()
        lead = self.make_lead()
        self.bot.handle_update(cb(100, f"done:{lead.pk}"))
        lead.refresh_from_db()
        self.assertTrue(lead.is_processed)
        self.assertIn("Обработана", self.api.of("edit_message_text")[-1][1][2])
        self.bot.handle_update(cb(100, f"done:{lead.pk}"))
        lead.refresh_from_db()
        self.assertFalse(lead.is_processed)

    def test_bad_callback_data_ignored(self):
        self.login()
        for data in ("call:abc", "drop:1", "call:", "", "call:999"):
            self.bot.handle_update(cb(100, data))
        self.assertEqual(self.api.of("send_contact"), [])

    def test_csv_export_neutralizes_formulas(self):
        self.login()
        self.make_lead(name="Eve Admin", track="=cmd")
        self.bot.handle_update(msg(100, "/leads_csv"))
        _, args, _ = self.api.of("send_document")[-1]
        body = args[2].decode("utf-8-sig")
        self.assertIn("'=cmd", body)
        self.assertIn("+998901234567", body)


@override_settings(TELEGRAM_BACKUP_PASSWORD=BACKUP_PASSWORD)
class BackupTests(BotCase):
    def setUp(self):
        super().setUp()
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)
        patcher = override_settings(BACKUP_DIR=Path(self.dir))
        patcher.enable()
        self.addCleanup(patcher.disable)

    def unzip(self, path):
        with pyzipper.AESZipFile(path) as zf:
            zf.setpassword(BACKUP_PASSWORD.encode())
            name = zf.namelist()[0]
            return name, zf.read(name)

    def test_sqlite_backup_is_valid_database_in_encrypted_zip(self):
        self.make_lead(name="BackupMe")
        path = backup.build_backup()
        with self.assertRaises(Exception):  # без пароля не читается
            with pyzipper.AESZipFile(path) as zf:
                zf.read(zf.namelist()[0])
        name, data = self.unzip(path)
        self.assertTrue(name.endswith(".sqlite3"))
        out = Path(self.dir) / "restored.sqlite3"
        out.write_bytes(data)
        con = sqlite3.connect(out)
        try:
            self.assertEqual(con.execute("select name from lead").fetchone()[0], "BackupMe")
            self.assertEqual(con.execute("pragma integrity_check").fetchone()[0], "ok")
        finally:
            con.close()
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_password_required(self):
        for pw in ("", "short"):
            with override_settings(TELEGRAM_BACKUP_PASSWORD=pw):
                with self.assertRaises(backup.BackupError):
                    backup.build_backup()
        self.assertEqual(list(Path(self.dir).iterdir()), [])

    def test_rotation_removes_only_old_backups(self):
        old, new, other = (Path(self.dir) / n for n in ("unigo-db-old.zip", "unigo-db-new.zip", "keep.txt"))
        for f in (old, new, other):
            f.write_text("x")
        import os
        os.utime(old, (1, 1))
        os.utime(other, (1, 1))
        self.assertEqual(backup.rotate(keep_days=14), 1)
        self.assertFalse(old.exists())
        self.assertTrue(new.exists() and other.exists())

    def test_big_archive_split_into_parts(self):
        big = Path(self.dir) / "x.zip"
        big.write_bytes(b"a" * 25)
        parts = backup.split_parts(big, part_size=10)
        self.assertEqual([n for n, _ in parts], ["x.zip.001", "x.zip.002", "x.zip.003"])
        self.assertEqual(b"".join(c for _, c in parts), b"a" * 25)
        self.assertEqual(len(backup.split_parts(big, part_size=100)), 1)

    def test_pg_dump_used_for_postgres_with_password_in_env_only(self):
        fake_db = {"NAME": "unigo", "USER": "u", "PASSWORD": "secret-pw", "HOST": "h", "PORT": "5432"}
        with mock.patch.object(backup.connection, "vendor", "postgresql"), \
                mock.patch.object(backup.shutil, "which", return_value="/usr/bin/pg_dump"), \
                mock.patch.dict(backup.settings.DATABASES, {"default": fake_db}), \
                mock.patch.object(backup.subprocess, "run") as run:
            def fake_run(cmd, **kw):
                Path(cmd[cmd.index("-f") + 1]).write_bytes(b"PGDMP")
            run.side_effect = fake_run
            path = backup.build_backup()
        cmd, kw = run.call_args[0][0], run.call_args[1]
        self.assertEqual(cmd[:2], ["pg_dump", "-Fc"])
        self.assertNotIn("secret-pw", " ".join(cmd))
        self.assertEqual(kw["env"]["PGPASSWORD"], "secret-pw")
        name, data = self.unzip(path)
        self.assertTrue(name.endswith(".dump"))
        self.assertEqual(data, b"PGDMP")

    def test_export_command_sends_encrypted_zip(self):
        self.login()
        self.bot.handle_update(msg(100, "/export"))
        _, args, _ = self.api.of("send_document")[-1]
        chat, name, content = args[0], args[1], args[2]
        self.assertEqual((chat, name.endswith(".zip")), (100, True))
        self.assertTrue(zipfile.is_zipfile(io.BytesIO(content)))

    def test_export_without_password_reports_error(self):
        self.login()
        with override_settings(TELEGRAM_BACKUP_PASSWORD=""):
            self.bot.handle_update(msg(100, "/export"))
        self.assertEqual(self.api.of("send_document"), [])
        self.assertIn("не создана", self.api.texts()[-1])

    def test_backup_command_sends_to_active_admins_only(self):
        self.login()
        self.login(chat=101, user="boss")
        User = get_user_model()
        other = User.objects.create_superuser("other", "o@x.uz", PASSWORD)
        self.login(chat=102, user="other")
        other.is_active = False
        other.save()
        api = FakeAPI()
        with mock.patch("tgbot.management.commands.telegram_backup.TelegramAPI", return_value=api):
            call_command("telegram_backup", stdout=io.StringIO())
        self.assertEqual(sorted(c[1][0] for c in api.of("send_document")), [100, 101])

    def test_backup_command_failure_notifies_and_fails(self):
        self.login()
        api = FakeAPI()
        with override_settings(TELEGRAM_BACKUP_PASSWORD=""), \
                mock.patch("tgbot.management.commands.telegram_backup.TelegramAPI", return_value=api):
            with self.assertRaises(CommandError):
                call_command("telegram_backup", stdout=io.StringIO())
        self.assertIn("не создана", api.texts(100)[-1])


class ApiTests(TestCase):
    def test_token_never_in_errors(self):
        api = TelegramAPI("123:SECRET")
        boom = requests.ConnectionError("HTTPSConnectionPool: /bot123:SECRET/sendMessage")
        with mock.patch("tgbot.api.requests.post", side_effect=boom):
            with self.assertRaises(TelegramError) as ctx:
                api.send_message(1, "hi")
        self.assertNotIn("SECRET", str(ctx.exception))
        self.assertIsNone(ctx.exception.__cause__)
        self.assertTrue(ctx.exception.__suppress_context__)

    def test_api_error_and_empty_token(self):
        api = TelegramAPI("1:x")
        resp = mock.Mock(status_code=403)
        resp.json.return_value = {"ok": False, "error_code": 403, "description": "Forbidden"}
        with mock.patch("tgbot.api.requests.post", return_value=resp):
            with self.assertRaises(TelegramError) as ctx:
                api.send_message(1, "hi")
        self.assertEqual(ctx.exception.code, 403)
        with self.assertRaises(TelegramError):
            TelegramAPI("")

    def test_run_bot_once_processes_updates_and_leads(self):
        api = FakeAPI()
        api.get_me = lambda: {"username": "unigo_bot"}
        api.get_updates = lambda offset, timeout: [msg(7, "/start")]
        with mock.patch("tgbot.management.commands.run_telegram_bot.TelegramAPI", return_value=api):
            call_command("run_telegram_bot", "--once", stdout=io.StringIO())
        self.assertTrue(any("/login" in t for t in api.texts(7)))
        self.assertTrue(api.of("delete_webhook") and api.of("set_my_commands"))
