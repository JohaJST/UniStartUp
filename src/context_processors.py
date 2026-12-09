from django.conf import settings
from django.utils import translation

from src import i18n


def APP_NAME(request):
    return {"APP_NAME": settings.APP_NAME}


def I18N(request):
    """Язык страницы и словарь статических переводов для base.html."""
    lang = translation.get_language() or settings.LANGUAGE_CODE
    if lang not in dict(settings.LANGUAGES):
        lang = settings.LANGUAGE_CODE
    return {
        "I18N_LANG": lang,
        "I18N_LANGS": [code for code, _ in settings.LANGUAGES],
        "I18N_VERSION": i18n.get_version(),
        "I18N_SCRIPT": i18n.get_script(lang),
    }
