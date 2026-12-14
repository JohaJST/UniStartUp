"""Приём заявок с формы курса: проверка и нормализация данных, токен формы."""

import re
import time

from django.core import signing

SALT = "unigo.lead-form"
MIN_FILL_SECONDS = 2          # быстрее человек форму не заполнит: это бот
TOKEN_MAX_AGE = 12 * 3600     # токен формы живёт 12 часов

# Имя: начинается с буквы, дальше буквы любых алфавитов, пробел, апостроф, точка, дефис.
_NAME_RE = re.compile(r"^[^\W\d_][\w .'’`ʻʼ\-]{1,99}$", re.UNICODE)
_TRACK_RE = re.compile(r"^[\w .\-]{1,50}$", re.UNICODE)
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f​-‏ -‮⁦-⁩﻿]")


class LeadError(Exception):
    """Невалидная заявка; code — машинный код причины (без персональных данных)."""

    def __init__(self, code):
        super().__init__(code)
        self.code = code


def clean_name(value):
    if not isinstance(value, str):
        raise LeadError("name")
    value = _CONTROL_RE.sub("", value)
    value = re.sub(r"\s+", " ", value).strip()
    if "_" in value or "\\" in value or not _NAME_RE.match(value):
        raise LeadError("name")
    return value


def clean_phone(value):
    """
    Приводит телефон к виду +998901234567.
    Принимает: +998 90 123-45-67, 998901234567, 90 123 45 67 (9 цифр = Узбекистан) и
    международные номера с «+» (8–15 цифр). Всё остальное — ошибка.
    """
    if not isinstance(value, str) or len(value) > 40:
        raise LeadError("phone")
    # Только ASCII-цифры: \d в Python понимает и арабо-индийские, и другие цифры Unicode,
    # через них один номер записывался бы по-разному и обходил лимит и защиту от дублей.
    if re.search(r"[^0-9\s()+\-.]", value, re.ASCII):
        raise LeadError("phone")
    plus = value.strip().startswith("+")
    if value.count("+") > (1 if plus else 0):
        raise LeadError("phone")
    digits = re.sub(r"[^0-9]", "", value)
    if plus:
        if not 8 <= len(digits) <= 15 or digits.startswith("0"):
            raise LeadError("phone")
        return "+" + digits
    if len(digits) == 9:
        return "+998" + digits
    if len(digits) == 12 and digits.startswith("998"):
        return "+" + digits
    raise LeadError("phone")


def clean_track(value):
    if not isinstance(value, str):
        return None
    value = re.sub(r"\s+", " ", _CONTROL_RE.sub("", value)).strip()
    return value if _TRACK_RE.match(value) else None


def make_token():
    return signing.dumps({"t": int(time.time())}, salt=SALT)


def check_token(token):
    """
    Возвращает 'ok', 'fast' (подозрительно быстро) или 'bad' (нет подписи/устарел).
    """
    if not isinstance(token, str) or len(token) > 200:
        return "bad"
    try:
        data = signing.loads(token, salt=SALT, max_age=TOKEN_MAX_AGE)
    except signing.BadSignature:
        return "bad"
    age = time.time() - data.get("t", 0)
    if age > TOKEN_MAX_AGE:
        return "bad"
    return "fast" if age < MIN_FILL_SECONDS else "ok"
