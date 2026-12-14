"""restore_db: распаковка, проверка формата, защита от ошибок; сама подмена БД проверена на файле SQLite."""

import io
import shutil
import sqlite3
import tempfile
from pathlib import Path
from unittest import mock

import pyzipper
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from core.models import Lead
from tgbot import backup, restore

PW = "zip-password-123456"


@override_settings(TELEGRAM_BACKUP_PASSWORD=PW)
class RestoreTests(TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir, True)
        p = override_settings(BACKUP_DIR=self.dir / "bk")
        p.enable()
        self.addCleanup(p.disable)

    def make_zip(self, member="x.sqlite3", data=b"hello", password=PW):
        path = self.dir / "in.zip"
        with pyzipper.AESZipFile(path, "w", compression=pyzipper.ZIP_DEFLATED, encryption=pyzipper.WZ_AES) as zf:
            zf.setpassword(password.encode())
            zf.setencryption(pyzipper.WZ_AES, nbits=256)
            zf.writestr(member, data)
        return path

    def test_full_cycle_backup_to_sqlite_file(self):
        Lead.objects.create(name="RestoreMe", phone="+998901234567")
        archive = backup.build_backup()
        path = restore.unpack(archive, self.dir, PW)
        self.assertEqual(restore.detect_format(path), "sqlite")
        # «живая» БД с другими данными
        target = self.dir / "live.sqlite3"
        con = sqlite3.connect(target)
        con.executescript("create table django_migrations(id integer); create table lead(name text); insert into lead values('old');")
        con.close()
        restore.restore_sqlite(path, target)
        con = sqlite3.connect(target)
        try:
            self.assertEqual(con.execute("select name from lead").fetchall(), [("RestoreMe",)])
        finally:
            con.close()

    def test_wrong_password_and_bad_archives(self):
        with self.assertRaisesMessage(restore.RestoreError, "пароль"):
            restore.unpack(self.make_zip(), self.dir, "wrong-password-1")
        two = self.dir / "two.zip"
        with pyzipper.AESZipFile(two, "w", encryption=pyzipper.WZ_AES) as zf:
            zf.setpassword(PW.encode())
            zf.writestr("a", b"1")
            zf.writestr("b", b"2")
        with self.assertRaisesMessage(restore.RestoreError, "один файл"):
            restore.unpack(two, self.dir, PW)
        with self.assertRaises(restore.RestoreError):
            restore.unpack(self.dir / "nope.zip", self.dir, PW)

    def test_traversal_member_name_is_not_used(self):
        out = restore.unpack(self.make_zip(member="../../evil.sqlite3", data=b"x"), self.dir, PW)
        self.assertEqual(out, self.dir / "restore.sqlite3")
        self.assertFalse((self.dir.parent / "evil.sqlite3").exists())

    def test_detect_format_and_foreign_files(self):
        junk = self.dir / "a.bin"
        junk.write_bytes(b"not a database")
        with self.assertRaises(restore.RestoreError):
            restore.detect_format(junk)
        dump = self.dir / "a.dump"
        dump.write_bytes(b"PGDMP\x01")
        self.assertEqual(restore.detect_format(dump), "pgdump")
        other = self.dir / "other.sqlite3"
        con = sqlite3.connect(other)
        con.execute("create table t(x)")
        con.close()
        with self.assertRaisesMessage(restore.RestoreError, "не копия базы Django"):
            restore.restore_sqlite(other, self.dir / "target.sqlite3")
        self.assertFalse(sqlite3.connect(self.dir / "target.sqlite3").execute("select count(*) from sqlite_master").fetchone()[0])

    def test_format_must_match_database(self):
        with self.assertRaisesMessage(restore.RestoreError, "не подходит"):
            restore.restore(self.dir / "x", "pgdump")  # тесты идут на SQLite

    def test_pg_restore_command(self):
        db = {"NAME": "unigo", "USER": "u", "PASSWORD": "pw-secret", "HOST": "h", "PORT": "5432"}
        with mock.patch.object(restore.settings, "DATABASES", {"default": db}), \
                mock.patch.object(restore.shutil, "which", return_value="/usr/bin/pg_restore"), \
                mock.patch.object(restore.subprocess, "run") as run:
            restore.restore_pg(self.dir / "f.dump")
        cmd, kw = run.call_args[0][0], run.call_args[1]
        self.assertIn("--single-transaction", cmd)  # при ошибке база остаётся прежней
        self.assertNotIn("pw-secret", " ".join(cmd))
        self.assertEqual(kw["env"]["PGPASSWORD"], "pw-secret")

    def test_command_asks_confirmation_and_makes_safety_backup(self):
        archive = self.make_zip(data=sqlite_bytes(self.dir))
        with mock.patch("tgbot.management.commands.restore_db.restore.restore") as do, \
                mock.patch("builtins.input", return_value="no"):
            with self.assertRaisesMessage(CommandError, "Отменено"):
                call_command("restore_db", str(archive), stdout=io.StringIO())
            do.assert_not_called()
        self.assertFalse((self.dir / "bk").exists())  # без подтверждения ничего не тронуто
        with mock.patch("tgbot.management.commands.restore_db.restore.restore") as do, \
                mock.patch("tgbot.management.commands.restore_db.call_command") as mig:
            call_command("restore_db", str(archive), "--yes", stdout=io.StringIO())
            do.assert_called_once()
            mig.assert_called_once()
        self.assertEqual(len(list((self.dir / "bk").glob("unigo-db-*.zip"))), 1)  # копия текущей БД сделана

    def test_command_stops_without_safety_password(self):
        archive = self.make_zip(data=sqlite_bytes(self.dir))
        with override_settings(TELEGRAM_BACKUP_PASSWORD=""), \
                mock.patch("getpass.getpass", return_value=PW), \
                mock.patch("tgbot.management.commands.restore_db.restore.restore") as do:
            with self.assertRaisesMessage(CommandError, "перед заменой"):
                call_command("restore_db", str(archive), "--yes", stdout=io.StringIO())
            do.assert_not_called()


def sqlite_bytes(directory):
    p = Path(directory) / "tmp.sqlite3"
    con = sqlite3.connect(p)
    con.execute("create table django_migrations(id integer)")
    con.commit()
    con.close()
    return p.read_bytes()
