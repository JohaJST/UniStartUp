from django.urls import path

from core import views

urlpatterns = [
    path("", views.home, name="home"),
    path("index", views.home),
    path("directions.html", views.directions, name="directions"),
    path("direction-detail.html", views.direction_detail, name="direction_detail"),
    path("universities.html", views.universities, name="universities"),
    path("university-detail.html", views.university_detail, name="university_detail"),
    path("track-detail.html", views.track_detail, name="track_detail"),
    path("subject-language.html", views.subject_language, name="subject_language"),
    path("subject-materials.html", views.subject_materials, name="subject_materials"),
    path("exam-instructions.html", views.exam_instructions, name="exam_instructions"),
    path("api/exam/<int:pk>/sample/", views.exam_sample, name="exam_sample"),
    path("exam-format.html", views.exam_format, name="exam_format"),
    path("result.html", views.result, name="result"),
    path("api/lead/", views.lead_create, name="lead_create"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap"),
    path("robots.txt", views.robots_txt, name="robots"),
    path("prep-course.html", views.prep_course, name="prep_course"),
]