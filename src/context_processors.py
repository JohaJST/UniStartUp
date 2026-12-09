import hashlib
from pathlib import Path

from django.conf import settings
from django.utils import translation

from src import i18n


def APP_NAME(request):
    return {"APP_NAME": settings.APP_NAME}


_STATIC_DIR = Path(settings.BASE_DIR) / "static"
_static_cache = {"stamp": None, "version": ""}


def _static_version():
    """Короткий хэш от времени изменения static/js и static/css.

    Добавляется к ссылкам как ?v=…: после обновления кода (например, смены
    ветки) браузер сразу берёт новые app.js / *.css, а не старые из кэша.
    Иначе новые шаблоны работают со старым app.js и падают (пустые списки,
    ключи вместо текста).
    """
    files = sorted(
        f for sub in ("js", "css") for f in (_STATIC_DIR / sub).glob("*.*") if f.is_file()
    )
    stamp = tuple((f.name, f.stat().st_mtime_ns, f.stat().st_size) for f in files)
    if stamp != _static_cache["stamp"]:
        digest = hashlib.md5(repr(stamp).encode()).hexdigest()[:10]
        _static_cache.update(stamp=stamp, version=digest)
    return _static_cache["version"]


def I18N(request):
    """Язык страницы и словарь статических переводов для base.html."""
    lang = translation.get_language() or settings.LANGUAGE_CODE
    if lang not in dict(settings.LANGUAGES):
        lang = settings.LANGUAGE_CODE
    return {
        "I18N_LANG": lang,
        "I18N_LANGS": [code for code, _ in settings.LANGUAGES],
        "I18N_VERSION": i18n.get_version(),
        "STATIC_VERSION": _static_version(),
        "I18N_SCRIPT": i18n.get_script(lang),
    }
