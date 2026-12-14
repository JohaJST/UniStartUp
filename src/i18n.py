"""
Статические переводы интерфейса (static/i18n/<lang>.json).

Один и тот же JSON используется в двух местах:
  * сервер (этот модуль) встраивает словарь текущего языка прямо в <head>
    страницы, поэтому первая отрисовка идёт сразу на нужном языке, без
    лишнего запроса и без «мигания»;
  * браузер (static/js/i18n.js) при переключении языка догружает
    static/i18n/<lang>.json и переводит страницу без перезагрузки.

Язык запроса определяет django.middleware.locale.LocaleMiddleware
(cookie qb_lang -> Accept-Language -> LANGUAGE_CODE), см. settings.py.
Динамические данные из БД переводит django-modeltranslation (core/translation.py).
"""

import hashlib
import json
from pathlib import Path

from django.conf import settings
from django.utils.html import _json_script_escapes
from django.utils.safestring import mark_safe

I18N_DIR = Path(settings.BASE_DIR) / "static" / "i18n"

_cache = {"stamp": None, "dicts": {}, "version": "", "scripts": {}}


def _stamp():
    return tuple(
        (code, (I18N_DIR / f"{code}.json").stat().st_mtime_ns)
        for code, _ in settings.LANGUAGES
        if (I18N_DIR / f"{code}.json").exists()
    )


def _load():
    """Читает все JSON один раз; перечитывает, только если файлы изменились."""
    stamp = _stamp()
    if _cache["stamp"] == stamp:
        return _cache
    digest = hashlib.md5()
    dicts = {}
    for code, _ in settings.LANGUAGES:
        path = I18N_DIR / f"{code}.json"
        raw = path.read_bytes() if path.exists() else b"{}"
        digest.update(raw)
        data = json.loads(raw)
        data.pop("_meta", None)
        dicts[code] = data
    _cache.update(stamp=stamp, dicts=dicts, version=digest.hexdigest()[:10], scripts={})
    return _cache


def get_dict(lang):
    """Словарь языка lang; недостающие ключи берутся из языка по умолчанию."""
    cache = _load()
    base = cache["dicts"].get(settings.LANGUAGE_CODE, {})
    if lang == settings.LANGUAGE_CODE:
        return dict(base)
    return {**base, **cache["dicts"].get(lang, {})}


def get_version():
    return _load()["version"]


def get_script(lang):
    """<script type="application/json" id="qb-i18n">…</script> для base.html (кэшируется).

    Как django json_script, но компактно и без \\uXXXX для кириллицы
    (русский словарь получается в ~3 раза меньше).
    """
    cache = _load()
    if lang not in cache["scripts"]:
        payload = json.dumps(get_dict(lang), ensure_ascii=False, separators=(",", ":"))
        payload = payload.translate(_json_script_escapes)
        cache["scripts"][lang] = mark_safe(
            f'<script id="qb-i18n" type="application/json">{payload}</script>'
        )
    return cache["scripts"][lang]
