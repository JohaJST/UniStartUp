"""
Страницы ошибок сайта (400, 403, CSRF, 404, 405, 429).

Рендерятся шаблоном errors/page.html в стиле сайта на языке посетителя.
Для запросов к /api/ и AJAX отдаётся JSON. Если сам шаблон не отрисовался
(например, сломан кэш/статика), возвращается автономная страница 500.html:
обработчик ошибки не должен падать сам.
"""

import logging

from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.template.loader import render_to_string
from django.utils import translation

from src import i18n

logger = logging.getLogger("core.errors")

# код -> (ключ перевода, показывать кнопку «Обновить»)
PAGES = {
    400: ("400", True),
    403: ("403", False),
    "csrf": ("csrf", True),
    404: ("404", False),
    405: ("405", False),
    429: ("429", True),
}


def wants_json(request):
    return request.path.startswith("/api/") or request.headers.get("x-requested-with") == "XMLHttpRequest"


def render_error(request, status, page=None, retry_after=None):
    """Ответ со страницей ошибки. page — ключ из PAGES (по умолчанию = status)."""
    page = page if page is not None else status
    key, can_reload = PAGES[page]
    if wants_json(request):
        response = JsonResponse({"ok": False, "error": key}, status=status)
    else:
        lang = getattr(request, "LANGUAGE_CODE", None) or settings.LANGUAGE_CODE
        if request.path.startswith("/" + settings.ADMIN_URL):  # админка всегда на своём языке
            lang = getattr(settings, "ADMIN_LANGUAGE_CODE", lang)
        try:
            with translation.override(lang):
                words = i18n.get_dict(translation.get_language())
                html = render_to_string(
                    "errors/page.html",
                    {
                        "status": status if page != "csrf" else 403,
                        "key": key,
                        "title": words.get(f"err_{key}_title", ""),
                        "text": words.get(f"err_{key}_text", ""),
                        "can_reload": can_reload,
                    },
                    request=request,
                )
            response = HttpResponse(html, status=status)
        except Exception:  # обработчик ошибки не должен падать сам
            logger.exception("error page render failed status=%s", status)
            response = HttpResponse(render_to_string("500.html"), status=status)
    if retry_after:
        response["Retry-After"] = str(retry_after)
    return response


def bad_request(request, exception=None):
    return render_error(request, 400)


def permission_denied(request, exception=None):
    return render_error(request, 403)


def page_not_found(request, exception=None):
    return render_error(request, 404)


def csrf_failure(request, reason=""):
    return render_error(request, 403, page="csrf")


def method_not_allowed(request, allowed=None):
    response = render_error(request, 405)
    if allowed:
        response["Allow"] = ", ".join(allowed)
    return response


def too_many_requests(request, retry_after=600):
    return render_error(request, 429, retry_after=retry_after)
