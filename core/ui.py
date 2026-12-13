"""Оформление карточек, которого нет в БД: цвета иконок направлений и знаков вузов."""

from urllib.parse import urlparse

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
