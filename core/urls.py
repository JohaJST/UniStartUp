from django.urls import path
from django.views.generic import RedirectView

from core import views

# Страницы сайта: подключаются в src/urls.py через i18n_patterns, адрес получает префикс языка
# (/uz/…, /ru/…, /en/…). Имена и пути внутри префикса не менялись.
i18n_urlpatterns = [
    path("", views.home, name="home"),
    # старый адрес главной: теперь один адрес на язык, а /index уходит на него (301)
    path("index", RedirectView.as_view(pattern_name="home", permanent=True, query_string=True)),
    path("directions.html", views.directions, name="directions"),
    path("direction-detail.html", views.direction_detail, name="direction_detail"),
    path("universities.html", views.universities, name="universities"),
    path("university-detail.html", views.university_detail, name="university_detail"),
    path("track-detail.html", views.track_detail, name="track_detail"),
    path("subject-language.html", views.subject_language, name="subject_language"),
    path("subject-materials.html", views.subject_materials, name="subject_materials"),
    path("exam-instructions.html", views.exam_instructions, name="exam_instructions"),
    path("exam-format.html", views.exam_format, name="exam_format"),
    path("result.html", views.result, name="result"),
    path("prep-course.html", views.prep_course, name="prep_course"),
]

# Без префикса языка: API, sitemap.xml и robots.txt (адреса общие для всех языков).
urlpatterns = [
    path("api/exam/<int:pk>/sample/", views.exam_sample, name="exam_sample"),
    path("api/lead/", views.lead_create, name="lead_create"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap"),
    path("robots.txt", views.robots_txt, name="robots"),
]
