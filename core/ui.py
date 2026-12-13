"""Оформление карточек, которого нет в БД: цвета иконок направлений и знаков вузов."""

import re
from urllib.parse import urlparse

from django.templatetags.static import static

# Цвет плитки-иконки направления (раньше был icon_color в моке; в БД не храним — решение Amina).
ICON_COLORS = {
    "engineering": "#0284C7",
    "architecture": "#EA580C",
    "it": "#059669",
    "finance": "#7C3AED",
    "medicine": "#DC2626",
    "law": "#4F46E5",
    "languages": "#0891B2",
    "business": "#CA8A04",
    "math": "#2563EB",
    "chemistry": "#16A34A",
    "biology": "#65A30D",
    "history": "#A16207",
    "geography": "#0D9488",
    "english": "#DB2777",
}
DEFAULT_ICON_COLOR = "#2563EB"

# Цвета монограммы вуза без логотипа (как в static/js/media.js), по короткому названию.
UNI_COLORS = {
    "ttpu": "#0F2A5C", "inha": "#1D4ED8", "tatu": "#334155", "wiut": "#0F172A",
    "mdist": "#B91C1C", "mdis": "#B91C1C", "webster": "#1E3A8A", "amity": "#B45309",
    "bmu": "#25356F", "newuu": "#0F2A5C", "cau": "#1B2A55", "kiut": "#0033A0",
}
_FALLBACK_UNI_COLORS = ["#0F2A5C", "#1D4ED8", "#B45309", "#334155", "#0033A0", "#1B2A55"]


def icon_color(icon):
    return ICON_COLORS.get(icon, DEFAULT_ICON_COLOR)


def uni_mark(university):
    """Данные для знака вуза: логотип из БД или монограмма."""
    text = university.short_name or university.name
    key = (university.short_name or "").lower()
    color = UNI_COLORS.get(key) or _FALLBACK_UNI_COLORS[university.pk % len(_FALLBACK_UNI_COLORS)]
    logo = university.logo.url if university.logo else ""
    return {"text": text, "color": color, "logo": logo, "is_long": not logo and len(text) > 6}


def safe_url(url):
    """Только http(s)-ссылки: javascript:, data: и прочее в href не попадают."""
    if not url:
        return ""
    parsed = urlparse(url.strip())
    return url.strip() if parsed.scheme in ("http", "https") and parsed.netloc else ""


_SHADE_PHOTO = "linear-gradient(135deg, rgba(15,42,92,0.93) 0%, rgba(21,56,120,0.82) 55%, rgba(13,34,74,0.91) 100%)"
_SHADE_PLAIN = "linear-gradient(135deg, rgba(15,42,92,0.90) 0%, rgba(21,56,120,0.74) 55%, rgba(13,34,74,0.88) 100%)"

# Запасные фото направлений, пока в админке не загружено своё (как было в media.js).
_DIRECTION_FALLBACK = {"it": "images/it_direction_bg.jfif"}


def hero_style(photo_url=""):
    """Значение style для hero: затемнение + фото (если есть)."""
    if not photo_url:
        return f"background-image: {_SHADE_PLAIN}"
    safe = photo_url.replace("'", "%27").replace("(", "%28").replace(")", "%29")
    return f"background-image: {_SHADE_PHOTO}, url('{safe}')"


def direction_hero_style(direction):
    if direction.bg_img:
        return hero_style(direction.bg_img.url)
    fallback = _DIRECTION_FALLBACK.get(direction.icon)
    return hero_style(static(fallback) if fallback else "")


def university_hero_style(university):
    return hero_style(university.bg.url if university.bg else "")


def tel_href(phone):
    """tel:+998… без пробелов и лишних символов; пустая строка, если цифр нет."""
    digits = re.sub(r"[^\d+]", "", phone or "")
    return f"tel:{digits}" if re.search(r"\d{5,}", digits) else ""


def site_label(url):
    host = urlparse(url).netloc if url else ""
    return host[4:] if host.startswith("www.") else host


def exam_label(track):
    """Строка экзамена программы или '' (если экзамена нет — строку не показываем)."""
    exams = list(track.entrance_exams.all())
    if not exams:
        return ""
    exam = exams[0]
    subjects = [r.subject.name for r in exam.subject_rules.all()]
    return f"{exam.name} ({', '.join(subjects)})" if subjects else exam.name


# Цвета плиток предметов: по порядку в списке (в БД цвета нет — решение Amina).
SUBJECT_COLORS = ["#2563EB", "#7C3AED", "#0891B2", "#EA580C", "#059669", "#DB2777"]


def subject_color(index):
    return SUBJECT_COLORS[index % len(SUBJECT_COLORS)]
