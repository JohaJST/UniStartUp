from django.conf import settings
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html, format_html_join
from modeltranslation.admin import TranslationStackedInline, TranslationTabularInline
from django.db.models import Count, Q

from core.models import Analiz_Steps, QuestionTopic, SampleAnswer, SampleQuestion, SampleTest

from .base import BaseModelAdmin, TranslatedModelAdmin


class SampleQuestionInline(TranslationStackedInline):
    model = SampleQuestion
    extra = 1
    fields = ("order", "topic", "text", "img")
    ordering = ("order", "pk")
    show_change_link = True  # Ссылка для быстрого перехода к редактированию ответов


class SampleAnswerInline(TranslationTabularInline):
    model = SampleAnswer
    extra = 4
    fields = ("order", "text", "is_correct", "why", "analiz", "img", "img_preview")
    readonly_fields = ("img_preview",)

    @admin.display(description="Превью")
    def img_preview(self, obj: SampleAnswer) -> str:
        return BaseModelAdmin.render_image(obj.img, height=40)


class AnalizStepsInline(TranslationTabularInline):
    model = Analiz_Steps
    extra = 1
    fields = ("step_num", "text", "math", "img", "img_preview")
    readonly_fields = ("img_preview",)
    ordering = ("step_num",)

    @admin.display(description="Превью")
    def img_preview(self, obj: Analiz_Steps) -> str:
        return BaseModelAdmin.render_image(obj.img, height=40)


@admin.register(SampleTest)
class SampleTestAdmin(TranslatedModelAdmin):
    list_display = ("title", "entrance_exam", "questions_count", "updated_at")
    list_filter = ("entrance_exam__university_tracks__university", "entrance_exam")
    list_select_related = ("entrance_exam",)
    search_fields = ("title", "entrance_exam__name")
    autocomplete_fields = ("entrance_exam",)
    readonly_fields = ("site_link", "created_at", "updated_at")
    inlines = (SampleQuestionInline,)

    fieldsets = (
        (
            "Пробный тест",
            {
                "fields": ("entrance_exam", "title", "desc", "site_link"),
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
            .annotate(_questions_count=Count("questions"))
        )

    @admin.display(description="На сайте")
    def site_link(self, obj: SampleTest) -> str:
        if not obj.pk:
            return "—"
        track = obj.entrance_exam.university_tracks.first()
        url = reverse("exam_format") + (f"?track={track.pk}" if track else "")
        return format_html('<a href="{}" target="_blank">Открыть пробный экзамен</a> (программа: {})', url, track or "—")

    @admin.display(description="Вопросов", ordering="_questions_count")
    def questions_count(self, obj: SampleTest) -> int:
        return obj._questions_count


@admin.register(SampleQuestion)
class SampleQuestionAdmin(TranslatedModelAdmin):
    list_display = (
        "id",
        "order",
        "short_text",
        "topic",
        "sample_test",
        "answers_count",
        "has_correct_answer",
        "img_thumb",
    )
    list_display_links = ("id", "short_text")
    list_editable = ("order",)
    ordering = ("sample_test", "order", "id")
    list_filter = ("topic", "sample_test", "sample_test__entrance_exam")
    list_select_related = ("sample_test", "sample_test__entrance_exam")
    search_fields = ("text", "sample_test__title")
    autocomplete_fields = ("sample_test",)
    readonly_fields = ("img_preview", "preview", "created_at", "updated_at")
    inlines = (SampleAnswerInline, AnalizStepsInline)

    fieldsets = (
        (
            "Вопрос",
            {
                "fields": ("sample_test", "order", "topic", "text"),
            },
        ),
        (
            "Как увидит пользователь (все языки)",
            {
                "fields": ("preview",),
                "description": "Сохраните вопрос, чтобы обновить превью. Формулы показаны в TeX.",
            },
        ),
        (
            "Изображение к вопросу",
            {
                "fields": ("img", "img_preview"),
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
            .annotate(
                _answers_count=Count("answers"),
                _correct_count=Count("answers", filter=Q(answers__is_correct=True)),
            )
        )

    @admin.display(description="Текст вопроса")
    def short_text(self, obj: SampleQuestion) -> str:
        return obj.text[:75] + ("..." if len(obj.text) > 75 else "")

    @admin.display(description="Картинка")
    def img_thumb(self, obj: SampleQuestion) -> str:
        return self.render_image(obj.img, height=36)

    @admin.display(description="Текущая картинка")
    def img_preview(self, obj: SampleQuestion) -> str:
        return self.render_image(obj.img, height=150)

    @admin.display(description="Превью")
    def preview(self, obj: SampleQuestion) -> str:
        if not obj.pk:
            return "—"
        blocks = []
        for code, label in settings.LANGUAGES:
            text = getattr(obj, f"text_{code}", None) or "—"
            answers = format_html_join(
                "",
                '<li style="{}">{}{}</li>',
                (
                    (
                        "color:#0a7a3d;font-weight:600" if a.is_correct else "",
                        getattr(a, f"text_{code}", None) or "—",
                        " ✓" if a.is_correct else "",
                    )
                    for a in obj.answers.all()
                ),
            )
            steps = format_html_join(
                "",
                "<li>{} <code>{}</code></li>",
                ((getattr(s, f"text_{code}", None) or "—", s.math or "") for s in obj.steps.all()),
            )
            blocks.append(format_html(
                '<div style="margin:0 0 14px"><b>{}</b><p>{}</p>{}<ol type="A" style="margin:6px 0 6px 20px">{}</ol>'
                '<div style="color:#666">Шаги разбора:</div><ol style="margin:4px 0 0 20px">{}</ol></div>',
                label, text, self.render_image(obj.img, height=90), answers, steps,
            ))
        return format_html_join("", "{}", ((b,) for b in blocks))

    @admin.display(description="Ответов", ordering="_answers_count")
    def answers_count(self, obj: SampleQuestion) -> int:
        return obj._answers_count

    @admin.display(description="Есть верный", boolean=True)
    def has_correct_answer(self, obj: SampleQuestion) -> bool:
        return obj._correct_count > 0


@admin.register(SampleAnswer)
class SampleAnswerAdmin(TranslatedModelAdmin):
    list_display = (
        "id",
        "short_text",
        "sample_question",
        "is_correct",
        "why",
        "img_thumb",
    )
    list_display_links = ("id", "short_text")
    list_editable = ("is_correct",)
    list_filter = ("is_correct", "sample_question__sample_test")
    list_select_related = ("sample_question", "sample_question__sample_test")
    search_fields = ("text", "why", "analiz", "sample_question__text")
    autocomplete_fields = ("sample_question",)
    readonly_fields = ("img_preview", "created_at", "updated_at")

    fieldsets = (
        (
            "Вариант ответа",
            {
                "fields": ("sample_question", "order", "text", "is_correct", "why", "analiz"),
            },
        ),
        (
            "Изображение к ответу",
            {
                "fields": ("img", "img_preview"),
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

    @admin.display(description="Ответ")
    def short_text(self, obj: SampleAnswer) -> str:
        return obj.text[:60] + ("..." if len(obj.text) > 60 else "")

    @admin.display(description="Картинка")
    def img_thumb(self, obj: SampleAnswer) -> str:
        return self.render_image(obj.img, height=36)

    @admin.display(description="Текущая картинка")
    def img_preview(self, obj: SampleAnswer) -> str:
        return self.render_image(obj.img, height=130)



@admin.register(Analiz_Steps)
class AnalizStepsAdmin(TranslatedModelAdmin):
    list_display = ("id", "question", "step_num", "short_text", "img_thumb")
    list_display_links = ("id", "short_text")
    list_select_related = ("question",)
    search_fields = ("text",)
    autocomplete_fields = ("question",)
    ordering = ("question_id", "step_num")
    readonly_fields = ("img_preview", "created_at", "updated_at")

    fieldsets = (
        (
            "Шаг разбора",
            {
                "fields": ("question", "step_num", "text", "math"),
            },
        ),
        (
            "Изображение к шагу",
            {
                "fields": ("img", "img_preview"),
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

    @admin.display(description="Текст шага")
    def short_text(self, obj: Analiz_Steps) -> str:
        return obj.text[:60] + ("..." if len(obj.text) > 60 else "")

    @admin.display(description="Картинка")
    def img_thumb(self, obj: Analiz_Steps) -> str:
        return self.render_image(obj.img, height=36)

    @admin.display(description="Текущая картинка")
    def img_preview(self, obj: Analiz_Steps) -> str:
        return self.render_image(obj.img, height=130)


@admin.register(QuestionTopic)
class QuestionTopicAdmin(TranslatedModelAdmin):
    list_display = ("name", "icon", "updated_at")
    search_fields = ("name",)
