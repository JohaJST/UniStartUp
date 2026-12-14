"""
SEO: мета-теги страниц, Open Graph / Twitter, canonical, sitemap.xml и robots.txt.

Язык сайта хранится в cookie qb_lang, адреса у языков общие, поэтому у страницы один адрес
(canonical) и один sitemap; тексты title/description отдаются на языке запроса.
Адреса вида /ru/… и hreflang пока не делаем.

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
         desc_args=None, image=None, noindex=False, params=None, path=None, og_type="website"):
    """
    Словарь `seo` для base.html.

    title / title_key — готовый заголовок или ключ из JSON; description — текст из БД (если пуст, берётся
    ключ desc_key с аргументами desc_args); image — адрес картинки (/media/…), иначе общая картинка сайта;
    params — параметры, которые входят в canonical (например {"id": 3}); noindex — закрыть страницу от поиска.
    """
    brand = settings.APP_NAME
    if title is None:
        title = tr(title_key) if title_key else brand
    description = clean_text(description) or clean_text(tr(desc_key, **(desc_args or {})))
    canonical = site_base(request) + (path if path is not None else request.path)
    if params:
        canonical += "?" + urlencode(params)
    return {
        "title": title,
        "description": description,
        "canonical": canonical,
        "image": absolute(request, image or static(DEFAULT_IMAGE)),
        "noindex": noindex,
        "og_type": og_type,
        "og_locale": OG_LOCALES.get(_lang(), "uz_UZ"),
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
    """[(адрес, дата изменения или None)]: публичные страницы, направления, вузы, программы, предметы."""
    from core.models import Direction, Subject, TopicMaterial, University, UniversityTrack

    base = site_base(request)
    entries = [(base + reverse(n), None) for n in ("home", "directions", "universities", "prep_course")]

    def add(url_name, key, qs):
        for pk, changed in qs.order_by("pk").values_list("pk", "updated_at"):
            entries.append((f"{base}{reverse(url_name)}?{key}={pk}", changed))

    add("direction_detail", "id", Direction.objects.all())
    add("university_detail", "id", University.objects.all())
    add("track_detail", "id", UniversityTrack.objects.all())
    add("subject_materials", "subjectId", Subject.objects.filter(pk__in=TopicMaterial.objects.values("subject_id")))
    return entries


def sitemap_xml(request):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, changed in sitemap_entries(request):
        lastmod = f"<lastmod>{changed.date().isoformat()}</lastmod>" if changed else ""
        lines.append(f"<url><loc>{escape(url)}</loc>{lastmod}</url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


# Страницы, которые не нужны в поиске: шаги пробного экзамена и выбор языка материалов.
ROBOTS_DISALLOW = (
    "/api/",
    "/exam-instructions.html",
    "/exam-format.html",
    "/result.html",
    "/subject-language.html",
)


def robots_txt(request):
    # Адрес админки здесь не пишем: он секретный (закрыт заголовком X-Robots-Tag, см. src/middleware.py).
    lines = ["User-agent: *", *(f"Disallow: {p}" for p in ROBOTS_DISALLOW), "",
             f"Sitemap: {site_base(request)}/sitemap.xml"]
    return "\n".join(lines) + "\n"
