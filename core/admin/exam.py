from django.contrib import admin
from modeltranslation.admin import TranslationTabularInline
from django.db.models import Sum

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
        "university_track",
        "correct_points",
        "penalty_points",
        "skip_points",
        "total_questions",
    )
    list_filter = ("university_track__university", "university_track__direction")
    list_select_related = ("university_track", "university_track__university")
    search_fields = (
        "name",
        "university_track__track_name",
        "university_track__university__name",
    )
    autocomplete_fields = ("university_track",)
    inlines = (ExamSubjectRuleInline, SampleTestInline)

    fieldsets = (
        (
            "Основная информация",
            {
                "fields": ("university_track", "name", "desc"),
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
        return (
            super()
            .get_queryset(request)
            .annotate(_total_questions=Sum("subject_rules__questions_count"))
        )

    @admin.display(description="Всего вопросов", ordering="_total_questions")
    def total_questions(self, obj: EntranceExam) -> int:
        return obj._total_questions or 0


@admin.register(ExamSubjectRule)
class ExamSubjectRuleAdmin(BaseModelAdmin):
    list_display = ("entrance_exam", "subject", "questions_count", "updated_at")
    list_editable = ("questions_count",)
    list_filter = ("subject", "entrance_exam__university_track__university")
    list_select_related = (
        "entrance_exam",
        "entrance_exam__university_track",
        "entrance_exam__university_track__university",
        "subject",
    )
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