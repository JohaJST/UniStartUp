"""
Единый поиск: одинаковая нормализация текста на сервере, в админке и (зеркально) в static/js/lists.js.

Что считается «одним и тем же»: регистр (в т. ч. кириллица), ё/е, все виды апострофов
(o' o‘ oʻ o’ o` -> o), лишние пробелы. Запрос из нескольких слов находит запись,
в которой есть КАЖДОЕ слово (в любом порядке и в любом из полей).
"""

import re
import unicodedata

from django.conf import settings
from django.db.models import F, TextField, Value
from django.db.models.functions import Cast, Coalesce, Lower, Replace

# Апострофы и похожие знаки: в узбекской латинице o', o‘, oʻ, o’ пишут как попало. Просто убираем.
APOSTROPHES = "'‘’‛ʻʼʹʽ′`´"
_APOS_RE = re.compile("[" + re.escape(APOSTROPHES) + "]")
_SPACES_RE = re.compile(r"\s+")


def normalize(text):
    """Строка для сравнения: NFKC, нижний регистр, ё->е, без апострофов, один пробел между словами."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", str(text)).lower().replace("ё", "е")
    return _SPACES_RE.sub(" ", _APOS_RE.sub("", text)).strip()


def langs_text(obj, *fields):
    """Значения полей на всех языках сайта (name_uz, name_ru, name_en ...) для строки поиска."""
    parts = []
    for field in fields:
        for code, _ in settings.LANGUAGES:
            value = getattr(obj, f"{field}_{code}", None)
            if value:
                parts.append(value)
    return normalize(" ".join(parts))


def db_normalized(path):
    """То же, что normalize(), но на стороне БД: для поля path (можно через __) в запросе."""
    text = TextField()
    expr = Lower(Coalesce(Cast(F(path), text), Value("", output_field=text), output_field=text))
    expr = Replace(expr, Value("ё", output_field=text), Value("е", output_field=text), output_field=text)
    for ch in APOSTROPHES:
        expr = Replace(expr, Value(ch, output_field=text), Value("", output_field=text), output_field=text)
    return expr


def expand_search_fields(model, fields):
    """
    Для каждого пути поиска возвращает пути по всем языковым колонкам:
    «university__name» -> university__name_uz, university__name_ru, university__name_en.
    Поля без перевода остаются как есть. Префиксы ^ = @ у Django игнорируются.
    """
    from modeltranslation.translator import NotRegistered, translator
    from modeltranslation.utils import build_localized_fieldname

    result = []
    for raw in fields:
        path = raw.lstrip("^=@$")
        *relations, last = path.split("__")
        current = model
        ok = True
        for rel in relations:
            try:
                current = current._meta.get_field(rel).related_model
            except Exception:
                ok = False
                break
        if not ok or current is None:
            result.append(path)
            continue
        try:
            translated = last in translator.get_options_for_model(current).fields
        except NotRegistered:
            translated = False
        if translated:
            prefix = "__".join(relations + [""]) if relations else ""
            result.extend(f"{prefix}{build_localized_fieldname(last, code)}" for code, _ in settings.LANGUAGES)
        else:
            result.append(path)
    return list(dict.fromkeys(result))
