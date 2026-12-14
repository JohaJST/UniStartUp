"""
Резервная копия БД: снимок -> zip с шифрованием AES-256 -> локальная папка (ротация) -> Telegram.

Формат снимка выбирается по базе:
- PostgreSQL (прод): `pg_dump -Fc` — родной сжатый формат, восстанавливается `pg_restore`;
  если pg_dump не найден, запасной вариант — `dumpdata` в JSON (восстановление: `loaddata`).
- SQLite (локально): безопасный backup API sqlite3 (согласованный снимок даже при записи).
Без пароля архива копия не создаётся: в ней хэши паролей админов и телефоны заявок.
"""

import logging
import os
import shutil
import sqlite3
import subprocess
import tempfile
import time
from datetime import datetime
from pathlib import Path

import pyzipper
from django.conf import settings
from django.core.management import call_command
from django.db import connection

logger = logging.getLogger("tgbot.backup")

MIN_PASSWORD_LENGTH = 12
# Лимит Bot API на загрузку файла — 50 МБ; режем с запасом.
TELEGRAM_PART_SIZE = 45 * 1024 * 1024
PREFIX = "unigo-db-"


class BackupError(Exception):
    pass


def _snapshot(dest_dir, stamp):
    """Кладёт в dest_dir файл-снимок и возвращает его путь."""
    if connection.vendor == "sqlite":
        path = Path(dest_dir) / f"{PREFIX}{stamp}.sqlite3"
        _sqlite_snapshot(path)
        return path
    if connection.vendor == "postgresql":
        if shutil.which("pg_dump"):
            return _pg_dump(Path(dest_dir) / f"{PREFIX}{stamp}.dump")
        logger.warning("pg_dump не найден, делаю копию через dumpdata (JSON)")
        return _dumpdata(Path(dest_dir) / f"{PREFIX}{stamp}.json")
    raise BackupError(f"Резервная копия для {connection.vendor} не поддерживается")


def _sqlite_snapshot(path):
    name = str(connection.settings_dict["NAME"])
    target = sqlite3.connect(path)
    try:
        if name == ":memory:" or "mode=memory" in name:
            # Только тесты: база в памяти; копируем текстом через живое соединение Django.
            connection.ensure_connection()
            target.executescript("\n".join(connection.connection.iterdump()))
        else:
            # Отдельное соединение только для чтения + backup API: согласованный снимок,
            # транзакции приложения не мешают, запись в базу не блокируется надолго.
            source = sqlite3.connect(f"file:{name}?mode=ro", uri=True)
            try:
                source.backup(target)
            finally:
                source.close()
    finally:
        target.close()


def _pg_dump(path):
    db = settings.DATABASES["default"]
    cmd = ["pg_dump", "-Fc", "--no-owner", "-h", str(db.get("HOST") or ""), "-p", str(db.get("PORT") or "5432"),
           "-U", str(db.get("USER") or ""), "-f", str(path), str(db["NAME"])]
    env = dict(os.environ, PGPASSWORD=str(db.get("PASSWORD") or ""))  # пароль не в аргументах (виден в ps)
    try:
        subprocess.run(cmd, env=env, check=True, capture_output=True, timeout=1800)
    except subprocess.CalledProcessError as exc:
        raise BackupError(f"pg_dump завершился с кодом {exc.returncode}") from None
    except subprocess.TimeoutExpired:
        raise BackupError("pg_dump не уложился в 30 минут") from None
    return path


def _dumpdata(path):
    with open(path, "w", encoding="utf-8") as fh:
        call_command("dumpdata", "--natural-foreign", "--exclude", "sessions", "--exclude", "contenttypes",
                     "--exclude", "admin.logentry", stdout=fh)
    return path


def _encrypt(src, dest, password):
    with pyzipper.AESZipFile(dest, "w", compression=pyzipper.ZIP_DEFLATED, encryption=pyzipper.WZ_AES) as zf:
        zf.setpassword(password.encode("utf-8"))
        zf.setencryption(pyzipper.WZ_AES, nbits=256)
        zf.write(src, arcname=Path(src).name)


def build_backup(now=None):
    """Создаёт зашифрованный архив в BACKUP_DIR и возвращает его путь."""
    password = settings.TELEGRAM_BACKUP_PASSWORD
    if len(password) < MIN_PASSWORD_LENGTH:
        raise BackupError(f"DJANGO_TELEGRAM_BACKUP_PASSWORD не задан или короче {MIN_PASSWORD_LENGTH} символов")
    out_dir = Path(settings.BACKUP_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        out_dir.chmod(0o700)
    except OSError:
        pass
    stamp = (now or datetime.now()).strftime("%Y%m%d-%H%M%S")
    dest = out_dir / f"{PREFIX}{stamp}.zip"
    with tempfile.TemporaryDirectory(prefix="unigo-bk-") as tmp:  # mkdtemp: права 0700
        snap = _snapshot(tmp, stamp)
        _encrypt(snap, dest, password)
    dest.chmod(0o600)
    logger.info("backup created size=%s", dest.stat().st_size)
    return dest


def rotate(keep_days=None, now=None):
    """Удаляет локальные копии старше keep_days дней. Возвращает число удалённых файлов."""
    keep_days = settings.BACKUP_KEEP_DAYS if keep_days is None else keep_days
    out_dir = Path(settings.BACKUP_DIR)
    if keep_days <= 0 or not out_dir.is_dir():
        return 0
    limit = (now.timestamp() if now else time.time()) - keep_days * 86400
    removed = 0
    for f in out_dir.glob(f"{PREFIX}*"):
        if f.is_file() and f.stat().st_mtime < limit:
            f.unlink()
            removed += 1
    return removed


def split_parts(path, part_size=TELEGRAM_PART_SIZE):
    """Файл больше лимита Telegram режем на части .001, .002 (склейка: cat part* > файл.zip)."""
    path = Path(path)
    size = path.stat().st_size
    if size <= part_size:
        return [(path.name, path.read_bytes())]
    parts = []
    with open(path, "rb") as fh:
        index = 1
        while chunk := fh.read(part_size):
            parts.append((f"{path.name}.{index:03d}", chunk))
            index += 1
    return parts


def human_size(n):
    for unit in ("Б", "КБ", "МБ", "ГБ"):
        if n < 1024 or unit == "ГБ":
            return f"{n:.0f} {unit}" if unit == "Б" else f"{n:.1f} {unit}"
        n /= 1024


def send_backup(api, chat_ids, path, label="Резервная копия БД"):
    """Отправляет архив (по частям, если большой) в чаты. Возвращает число чатов, куда дошло."""
    path = Path(path)
    parts = split_parts(path)
    delivered = 0
    for chat_id in chat_ids:
        try:
            for i, (name, content) in enumerate(parts, 1):
                suffix = f" (часть {i}/{len(parts)})" if len(parts) > 1 else ""
                caption = f"🗄 {label}{suffix}\n{datetime.now():%d.%m.%Y %H:%M} · {human_size(path.stat().st_size)}\nАрхив зашифрован паролем из .env сервера."
                api.send_document(chat_id, name, content, caption)
            delivered += 1
        except Exception as exc:  # noqa: BLE001 — один недоступный чат не должен срывать остальные
            logger.warning("backup send failed chat=%s err=%s", chat_id, type(exc).__name__)
    return delivered
