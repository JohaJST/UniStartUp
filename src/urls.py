"""
URL configuration for src project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.conf.urls.i18n import i18n_patterns
from django.urls import path, include

from core import urls as core_urls

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
]

# Адреса без языка: API, sitemap.xml, robots.txt.
urlpatterns += core_urls.urlpatterns

# Страницы сайта живут под префиксом языка: /uz/…, /ru/…, /en/… (корень «/» и старые адреса без
# префикса переводит на язык посетителя SiteLocaleMiddleware, см. src/middleware.py).
urlpatterns += i18n_patterns(
    path("", include(core_urls.i18n_urlpatterns)),
    prefix_default_language=True,
)

# static() работает только при DEBUG=True; на сервере статику и /media/ отдаёт nginx (docs/DEPLOY.md).
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
