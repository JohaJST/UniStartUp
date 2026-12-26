"""
SEO: мета-теги страниц, Open Graph / Twitter, canonical, sitemap.xml и robots.txt.

У каждого языка свой адрес с префиксом (/uz/…, /ru/…, /en/…, см. src/urls.py): canonical указывает на
адрес текущего языка, rel="alternate" hreflang — на все языки плюс x-default (язык по умолчанию),
sitemap.xml перечисляет страницы во всех языках с xhtml:link-альтернативами.
Cookie qb_lang запоминает выбор для редиректа с корня «/» и не влияет на языковые адреса.

Тексты: данные из БД (modeltranslation) и ключи seo_* / title_* из static/i18n/*.json.
"""

import re
from urllib.parse import urlencode
from xml.sax.saxutils import escape

from django.conf import settings
from django.templatetags.static import static
from django.urls import reverse
from django.utils import translation
from django.utils.html import strip_tags

from src import i18n

DESCRIPTION_MAX = 160
DEFAULT_IMAGE = "images/og-default.png"
OG_LOCALES = {"uz": "uz_UZ", "ru": "ru_RU", "en": "en_US"}

_LANG_PREFIX = re.compile(r"^/(?:%s)(?=/|$)" % "|".join(re.escape(code) for code, _ in settings.LANGUAGES))


def localize_path(path, lang):
    """Тот же адрес на другом языке: /ru/directions.html -> /en/directions.html (путь без префикса получает его)."""
    if _LANG_PREFIX.match(path):
        return _LANG_PREFIX.sub(f"/{lang}", path, count=1)
    return f"/{lang}{path}"


def alternates(base, path, query=""):
    """[(hreflang, абсолютный адрес)] для всех языков и x-default (язык по умолчанию)."""
    items = [(code, f"{base}{localize_path(path, code)}{query}") for code, _ in settings.LANGUAGES]
    items.append(("x-default", f"{base}{localize_path(path, settings.LANGUAGE_CODE)}{query}"))
    return items


def site_base(request):
    """https://домен без «/» в конце: DJANGO_SITE_URL, иначе адрес текущего запроса."""
    return settings.SITE_URL or request.build_absolute_uri("/").rstrip("/")


def absolute(request, url):
    """Абсолютный адрес для ссылки вида «/…» (в том числе /media/…); полный http(s) оставляем как есть."""
    if url.startswith(("http://", "https://")):
        return url
    return site_base(request) + url


def clean_text(text, limit=DESCRIPTION_MAX):
    """Описание для мета-тега: без HTML и переносов, не длиннее limit (обрезка по слову, «…»)."""
    text = re.sub(r"\s+", " ", strip_tags(text or "")).strip()
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,.;:—-")
    return (cut or text[: limit - 1]) + "…"


def _lang():
    lang = translation.get_language() or settings.LANGUAGE_CODE
    return lang if lang in dict(settings.LANGUAGES) else settings.LANGUAGE_CODE


def tr(key, **args):
    """Статический перевод ключа на языке запроса ({brand} подставляется сам)."""
    text = i18n.get_dict(_lang()).get(key, key)
    if isinstance(text, dict):  # плюральная форма: для мета-тегов не нужна
        text = text.get("other", "")
    args.setdefault("brand", settings.APP_NAME)
    try:
        return text.format(**args)
    except (KeyError, IndexError, ValueError):
        return text


def page(request, *, title=None, title_key=None, description=None, desc_key="seo_default_desc",
         desc_args=None, image=None, noindex=False, params=None, og_type="website"):
    """
    Словарь `seo` для base.html.

    title / title_key — готовый заголовок или ключ из JSON; description — текст из БД (если пуст, берётся
    ключ desc_key с аргументами desc_args); image — адрес картинки (/media/…), иначе общая картинка сайта;
    params — параметры, которые входят в canonical и hreflang-адреса (например {"id": 3}); noindex — закрыть
    страницу от поиска (у неё нет hreflang-альтернатив).
    """
    brand = settings.APP_NAME
    if title is None:
        title = tr(title_key) if title_key else brand
    description = clean_text(description) or clean_text(tr(desc_key, **(desc_args or {})))
    base = site_base(request)
    query = "?" + urlencode(params) if params else ""
    canonical = base + request.path + query
    lang = _lang()
    alts = [] if noindex else alternates(base, request.path, query)
    return {
        "title": title,
        "description": description,
        "canonical": canonical,
        "image": absolute(request, image or static(DEFAULT_IMAGE)),
        "noindex": noindex,
        "og_type": og_type,
        "og_locale": OG_LOCALES.get(lang, "uz_UZ"),
        "og_locale_alternates": [] if noindex else [OG_LOCALES[c] for c, _ in settings.LANGUAGES if c != lang],
        "alternates": [{"hreflang": h, "url": u} for h, u in alts],
        "site_name": brand,
    }


def image_url(*fields):
    """Первая заполненная картинка из полей модели или None. SVG не годится для соцсетей."""
    for f in fields:
        if f and not f.name.lower().endswith(".svg"):
            return f.url
    return None


# --- sitemap.xml и robots.txt -------------------------------------------------------------

def sitemap_entries(request):
    """[(путь с языковым префиксом по умолчанию + ?query, дата изменения или None)] публичных страниц."""
    from core.models import Direction, Subject, TopicMaterial, University, UniversityTrack

    with translation.override(settings.LANGUAGE_CODE):
        entries = [(reverse(n), None) for n in ("home", "directions", "universities", "prep_course")]

        def add(url_name, key, qs):
            for pk, changed in qs.order_by("pk").values_list("pk", "updated_at"):
                entries.append((f"{reverse(url_name)}?{key}={pk}", changed))

        add("direction_detail", "id", Direction.objects.all())
        add("university_detail", "id", University.objects.all())
        add("track_detail", "id", UniversityTrack.objects.all())
        add("subject_materials", "subjectId", Subject.objects.filter(pk__in=TopicMaterial.objects.values("subject_id")))
    return entries


def sitemap_xml(request):
    """Каждая страница на каждом языке: отдельный <url>, в нём xhtml:link на все языки и x-default."""
    base = site_base(request)
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for path_query, changed in sitemap_entries(request):
        path, _, query = path_query.partition("?")
        query = "?" + query if query else ""
        links = "".join(
            f'<xhtml:link rel="alternate" hreflang="{hreflang}" href="{escape(url, {chr(34): "&quot;"})}"/>'
            for hreflang, url in alternates(base, path, query)
        )
        lastmod = f"<lastmod>{changed.date().isoformat()}</lastmod>" if changed else ""
        for code, _name in settings.LANGUAGES:
            loc = escape(f"{base}{localize_path(path, code)}{query}")
            lines.append(f"<url><loc>{loc}</loc>{lastmod}{links}</url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


# Страницы, которые не нужны в поиске: шаги пробного экзамена и выбор языка материалов.
_CLOSED_PAGES = ("exam-instructions.html", "exam-format.html", "result.html", "subject-language.html")
ROBOTS_DISALLOW = (
    "/api/",
    *(f"/{code}/{page}" for page in _CLOSED_PAGES for code, _ in settings.LANGUAGES),
    *(f"/{page}" for page in _CLOSED_PAGES),  # старые адреса без языка (301 на языковые)
)


def robots_txt(request):
    # Адрес админки здесь не пишем: он секретный (закрыт заголовком X-Robots-Tag, см. src/middleware.py).
    lines = ["User-agent: *", *(f"Disallow: {p}" for p in ROBOTS_DISALLOW), "",
             f"Sitemap: {site_base(request)}/sitemap.xml"]
    return "\n".join(lines) + "\n"
