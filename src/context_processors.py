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


_LOGOS_DIR = _STATIC_DIR / "images" / "universities" / "logos"
_LOGO_EXT = (".png", ".svg", ".webp", ".jpg", ".jpeg")
_logo_cache = {"stamp": None, "files": {}}


def uni_logos():
    """{slug: имя файла} для логотипов из static/images/universities/logos/.

    Файл `<slug>.png` (или .svg/.webp/.jpg) подхватывается сам, без правки кода.
    Список встраивается в страницу (window.UG_LOGOS), поэтому браузер запрашивает
    только существующие файлы и в консоли нет 404.
    """
    if not _LOGOS_DIR.is_dir():
        return {}
    files = sorted(f for f in _LOGOS_DIR.iterdir() if f.suffix.lower() in _LOGO_EXT)
    stamp = tuple((f.name, f.stat().st_mtime_ns) for f in files)
    if stamp != _logo_cache["stamp"]:
        found = {}
        for ext in _LOGO_EXT:  # при двух файлах с одним именем побеждает более ранний формат
            for f in files:
                if f.suffix.lower() == ext:
                    found.setdefault(f.stem.lower(), f.name)
        _logo_cache.update(stamp=stamp, files=found)
    return _logo_cache["files"]


def UNI_LOGOS(request):
    return {"UNI_LOGOS": uni_logos()}


def SEO(request):
    """Запасные мета-теги, если view не передала свои (`seo` из core.seo.page): такая страница закрыта от поиска."""
    from core import seo

    return {"seo": seo.page(request, noindex=True)}


def ANALYTICS(request):
    """Данные для подключения Umami в base.html (пусто, если аналитика выключена)."""
    if not settings.UMAMI_ENABLED:
        return {"UMAMI": None}
    return {"UMAMI": {"website_id": settings.UMAMI_WEBSITE_ID, "script_url": settings.UMAMI_SCRIPT_URL}}
