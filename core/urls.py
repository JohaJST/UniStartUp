from django.urls import path

from core import views

urlpatterns = [
    path("", views.home, name="home"),
    path("index", views.home),
    path("directions", views.directions, name="directions"),
    path("direction-detail", views.direction_detail, name="direction_detail"),
    path("universities", views.universities, name="universities"),
    path("university-detail", views.university_detail, name="university_detail"),
    path("track-detail", views.track_detail, name="track_detail"),
    path("subject-materials", views.subject_materials, name="subject_materials"),
    path("exam-format", views.exam_format, name="exam_format"),
    path("result", views.result, name="result"),
    path("prep-course", views.prep_course, name="prep_course"),
]