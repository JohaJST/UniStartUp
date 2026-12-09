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
        if admin_lang and request.path.startswith("/admin/"):
            translation.activate(admin_lang)
            request.LANGUAGE_CODE = admin_lang
        return self.get_response(request)
