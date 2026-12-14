"""
Мониторинг ошибок (Sentry) и аналитика посещений (Umami).

Оба сервиса включаются только переменными окружения и по умолчанию выключены:
без DJANGO_SENTRY_DSN / DJANGO_UMAMI_WEBSITE_ID ничего не подключается и никуда не отправляется.
"""

import re
from urllib.parse import urlsplit

# Имена полей/заголовков, значения которых нельзя отправлять наружу.
_SENSITIVE_KEY = re.compile(
    r"pass|pwd|secret|token|csrf|session|cookie|authorization|api[-_]?key|phone|tel|name|email|dsn",
    re.IGNORECASE,
)
# Телефон и e-mail внутри произвольного текста (сообщение исключения, URL).
_PHONE = re.compile(r"\+?\d[\d\s().-]{7,}\d")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_MASK = "[Filtered]"


def _scrub_text(value):
    value = _EMAIL.sub(_MASK, value)
    return _PHONE.sub(_MASK, value)


def scrub(obj, key=""):
    """Рекурсивно вычищает чувствительные значения из события Sentry."""
    if key and _SENSITIVE_KEY.search(str(key)):
        return _MASK
    if isinstance(obj, dict):
        return {k: scrub(v, k) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [scrub(v, key) for v in obj]
    if isinstance(obj, str):
        return _scrub_text(obj)
    return obj


def before_send(event, hint):
    """Убирает тело запроса, cookie, пользователя и PII-похожие значения."""
    request = event.get("request")
    if isinstance(request, dict):
        for field in ("data", "cookies", "query_string"):
            request.pop(field, None)
    event.pop("user", None)
    return scrub(event)


def init_sentry(dsn, environment, release="", traces_sample_rate=0.0):
    """Подключает Sentry. Вызывается из settings.py только при заданном DSN."""
    import sentry_sdk

    sentry_sdk.init(
        dsn=dsn,
        environment=environment,
        release=release or None,
        send_default_pii=False,
        traces_sample_rate=traces_sample_rate,
        max_request_body_size="never",
        include_local_variables=False,
        before_send=before_send,
    )


def umami_origins(script_url):
    """Из адреса скрипта Umami получает (источник скрипта, источник отправки событий) для CSP."""
    parts = urlsplit(script_url)
    if parts.scheme != "https" or not parts.netloc:
        return "", ""
    script_origin = f"https://{parts.netloc}"
    # Umami Cloud отдаёт скрипт с cloud.umami.is, а события принимает api-gateway.umami.is.
    collect_origin = "https://api-gateway.umami.is" if parts.netloc == "cloud.umami.is" else script_origin
    return script_origin, collect_origin
