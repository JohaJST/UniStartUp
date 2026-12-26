from django.conf import settings
from django.http import HttpResponsePermanentRedirect, HttpResponseRedirect
from django.middleware.locale import LocaleMiddleware
from django.utils import translation
from django.utils.cache import patch_cache_control


class SiteLocaleMiddleware(LocaleMiddleware):
    """
    LocaleMiddleware для адресов с префиксом языка (/uz/, /ru/, /en/).

    Язык запроса: префикс в адресе -> cookie qb_lang -> Accept-Language -> LANGUAGE_CODE.
    Если адрес без префикса не найден, но с префиксом существует, отправляем на него:
      * корень «/» -> 302: язык выбирается по посетителю, поэтому редирект не постоянный;
      * старые адреса (/directions.html, /index и т. п.) -> 301: поисковики переносят вес на языковые адреса.
    Такие редиректы зависят от Cookie и Accept-Language (Django ставит Vary); дополнительно запрещаем
    кэшировать их в браузере, иначе первый выбранный язык «залипнет» у посетителя.
    Страницы с префиксом от cookie не зависят: у них нет ни Vary, ни Set-Cookie.
    """

    response_redirect_class = HttpResponsePermanentRedirect

    def process_response(self, request, response):
        was_missing = response.status_code == 404
        response = super().process_response(request, response)
        if was_missing and isinstance(response, HttpResponsePermanentRedirect):
            if request.path_info == "/":
                temporary = HttpResponseRedirect(response["Location"])
                for header, value in response.headers.items():
                    temporary.headers.setdefault(header, value)
                response = temporary
            patch_cache_control(response, private=True, no_cache=True, max_age=0)
        return response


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
