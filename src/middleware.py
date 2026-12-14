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


class RobotsTagMiddleware:
    """
    Заголовок X-Robots-Tag: noindex для того, что не должно попадать в поиск:
    админка, API, страницы ошибок (статус 4xx/5xx).

    Адрес админки в robots.txt не пишем (он секретный), закрываем его только здесь.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        path = request.path
        if (
            response.status_code >= 400
            or path.startswith("/" + settings.ADMIN_URL)
            or path.startswith("/api/")
        ):
            response.headers.setdefault("X-Robots-Tag", "noindex, nofollow")
        return response
