from django.conf import settings
from django.utils import translation


class AdminLanguageMiddleware:
    """
    Админка всегда на ADMIN_LANGUAGE_CODE (русском): все подписи моделей
    в проекте русские. Язык сайта (cookie qb_lang) при этом не меняется.
    Ставится сразу после LocaleMiddleware.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        admin_lang = getattr(settings, "ADMIN_LANGUAGE_CODE", None)
        if admin_lang and request.path.startswith("/" + settings.ADMIN_URL):
            translation.activate(admin_lang)
            request.LANGUAGE_CODE = admin_lang
        return self.get_response(request)



class SecurityHeadersMiddleware:
    """
    Дополнительные заголовки безопасности, которых нет в Django «из коробки»:
    Permissions-Policy отключает ненужные сайту возможности браузера
    (камера, микрофон, геолокация и т. п.).
    """

    PERMISSIONS_POLICY = (
        "accelerometer=(), camera=(), geolocation=(), gyroscope=(), "
        "magnetometer=(), microphone=(), payment=(), usb=(), interest-cohort=()"
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.headers.setdefault("Permissions-Policy", self.PERMISSIONS_POLICY)
        return response


class MaintenanceMiddleware:
    """
    Режим техработ (DJANGO_MAINTENANCE=1): всё, кроме админки, статики и медиа,
    отвечает 503 с автономной страницей templates/503.html и Retry-After.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, "MAINTENANCE_MODE", False):
            allowed = ("/" + settings.ADMIN_URL, settings.STATIC_URL, settings.MEDIA_URL)
            if not request.path.startswith(allowed):
                from django.http import HttpResponse, JsonResponse
                from django.template.loader import render_to_string

                if request.path.startswith("/api/"):
                    response = JsonResponse({"ok": False, "error": "maintenance"}, status=503)
                else:
                    response = HttpResponse(render_to_string("503.html"), status=503)
                response["Retry-After"] = str(settings.MAINTENANCE_RETRY_AFTER)
                response["Cache-Control"] = "no-store"
                return response
        return self.get_response(request)


class ErrorPagesMiddleware:
    """405 от декораторов @require_* (пустой ответ Django) заменяем страницей сайта."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        admin_prefix = "/" + settings.ADMIN_URL
        if response.status_code == 405 and not request.path.startswith(admin_prefix):
            from core.error_views import method_not_allowed

            allowed = [m.strip() for m in response.get("Allow", "").split(",") if m.strip()]
            return method_not_allowed(request, allowed)
        return response
