"""
Восстановление БД из копии, которую делает tgbot.backup (zip AES-256 или распакованный файл).

Формат определяется по содержимому и должен совпадать с текущей СУБД:
SQLite-файл -> SQLite, `pg_dump -Fc` (.dump) -> PostgreSQL, JSON dumpdata -> любая (через flush + loaddata).
"""

import os
import shutil
import sqlite3
import subprocess
import zipfile
from pathlib import Path

import pyzipper
from django.conf import settings
from django.core.management import call_command
from django.db import connection, connections

MAX_UNPACKED = 8 * 1024 ** 3
SQLITE_MAGIC = b"SQLite format 3\x00"
PG_MAGIC = b"PGDMP"


class RestoreError(Exception):
    pass


def detect_format(path):
    with open(path, "rb") as fh:
        head = fh.read(16)
    if head.startswith(SQLITE_MAGIC):
        return "sqlite"
    if head.startswith(PG_MAGIC):
        return "pgdump"
    if head.lstrip()[:1] in (b"[", b"{") and str(path).endswith(".json"):
        return "json"
    raise RestoreError("Неизвестный формат файла (ожидаю SQLite, pg_dump .dump или JSON dumpdata)")


def unpack(src, dest_dir, password):
    """Возвращает путь к файлу копии: распаковывает zip (в безопасное имя) либо берёт файл как есть."""
    src = Path(src)
    if not src.is_file():
        raise RestoreError(f"Файл не найден: {src}")
    if not pyzipper.is_zipfile(src):
        return src
    try:
        with pyzipper.AESZipFile(src) as zf:
            infos = [i for i in zf.infolist() if not i.is_dir()]
            if len(infos) != 1:
                raise RestoreError("В архиве должен быть ровно один файл")
            info = infos[0]
            if info.file_size > MAX_UNPACKED:
                raise RestoreError("Архив слишком большой после распаковки")
            zf.setpassword(password.encode("utf-8"))
            suffix = Path(info.filename).suffix.lower()  # имя из архива не используем: защита от ../
            out = Path(dest_dir) / f"restore{suffix}"
            with zf.open(info) as fh_in, open(out, "wb") as fh_out:
                shutil.copyfileobj(fh_in, fh_out)
            return out
    except RuntimeError:
        raise RestoreError("Неверный пароль архива") from None
    except zipfile.BadZipFile as exc:
        raise RestoreError(f"Архив повреждён: {type(exc).__name__}") from None


def restore_sqlite(src, target):
    """Проверяет файл копии и переносит его в живую БД через backup API (подменяет данные целиком)."""
    source = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    try:
        if source.execute("pragma integrity_check").fetchone()[0] != "ok":
            raise RestoreError("Файл копии повреждён (integrity_check)")
        tables = {r[0] for r in source.execute("select name from sqlite_master where type='table'")}
        if "django_migrations" not in tables:
            raise RestoreError("Это не копия базы Django (нет таблицы django_migrations)")
        dest = sqlite3.connect(target, timeout=30)
        try:
            source.backup(dest)
        finally:
            dest.close()
    finally:
        source.close()


def restore_pg(src):
    db = settings.DATABASES["default"]
    cmd = ["pg_restore", "--clean", "--if-exists", "--no-owner", "--single-transaction",
           "-h", str(db.get("HOST") or ""), "-p", str(db.get("PORT") or "5432"),
           "-U", str(db.get("USER") or ""), "-d", str(db["NAME"]), str(src)]
    env = dict(os.environ, PGPASSWORD=str(db.get("PASSWORD") or ""))
    if not shutil.which("pg_restore"):
        raise RestoreError("pg_restore не найден (установите postgresql-client)")
    try:
        subprocess.run(cmd, env=env, check=True, capture_output=True, timeout=3600)
    except subprocess.CalledProcessError as exc:
        raise RestoreError(f"pg_restore завершился с кодом {exc.returncode}; база осталась прежней") from None


def restore_json(src):
    connections.close_all()
    call_command("flush", interactive=False, verbosity=0)
    call_command("loaddata", str(src), verbosity=0)


def restore(path, kind):
    """Восстанавливает файл `path` формата `kind` в текущую БД; формат должен подходить СУБД."""
    vendor = connection.vendor
    if kind == "sqlite":
        if vendor != "sqlite":
            raise RestoreError(f"Копия SQLite не подходит для {vendor}: форматы несовместимы")
        name = str(connection.settings_dict["NAME"])
        connection.close()
        restore_sqlite(path, name)
    elif kind == "pgdump":
        if vendor != "postgresql":
            raise RestoreError(f"Копия pg_dump не подходит для {vendor}")
        connection.close()
        restore_pg(path)
    else:
        restore_json(path)
    connections.close_all()
