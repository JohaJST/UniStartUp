from django.contrib import admin
from modeltranslation.admin import TranslationTabularInline

from core.models import EntranceExam, ExamSubjectRule, SampleTest

from .base import BaseModelAdmin, TranslatedModelAdmin


class ExamSubjectRuleInline(admin.TabularInline):
    model = ExamSubjectRule
    extra = 1
    autocomplete_fields = ("subject",)
    fields = ("subject", "questions_count")


class SampleTestInline(TranslationTabularInline):
    model = SampleTest
    extra = 0
    fields = ("title", "desc")
    show_change_link = True


@admin.register(EntranceExam)
class EntranceExamAdmin(TranslatedModelAdmin):
    list_display = (
        "name",
        "tracks_list",
        "correct_points",
        "penalty_points",
        "skip_points",
        "total_questions",
    )
    list_filter = ("university_tracks__university", "university_tracks__direction")
    search_fields = (
        "name",
        "university_tracks__track_name",
        "university_tracks__university__name",
    )
    autocomplete_fields = ("university_tracks",)
    inlines = (ExamSubjectRuleInline, SampleTestInline)

    fieldsets = (
        (
            "Основная информация",
            {
                "fields": ("university_tracks", "name", "desc"),
            },
        ),
        (
            "Система оценивания",
            {
                "fields": (("correct_points", "penalty_points", "skip_points"), ("duration_minutes", "total_questions")),
            },
        ),
        (
            "Служебная информация",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("subject_rules", "university_tracks__university")

    @admin.display(description="Всего вопросов")
    def total_questions(self, obj: EntranceExam) -> int:
        return sum(r.questions_count for r in obj.subject_rules.all())

    @admin.display(description="Программы")
    def tracks_list(self, obj: EntranceExam) -> str:
        tracks = list(obj.university_tracks.all())
        if not tracks:
            return "—"
        shown = ", ".join(str(t) for t in tracks[:3])
        return shown + (f" и ещё {len(tracks) - 3}" if len(tracks) > 3 else "")


@admin.register(ExamSubjectRule)
class ExamSubjectRuleAdmin(BaseModelAdmin):
    list_display = ("entrance_exam", "subject", "questions_count", "updated_at")
    list_editable = ("questions_count",)
    list_filter = ("subject", "entrance_exam__university_tracks__university")
    list_select_related = ("entrance_exam", "subject")
    search_fields = ("entrance_exam__name", "subject__name")
    autocomplete_fields = ("entrance_exam", "subject")

    fieldsets = (
        (
            "Правило распределения вопросов",
            {
                "fields": ("entrance_exam", "subject", "questions_count"),
            },
        ),
        (
            "Служебная информация",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )