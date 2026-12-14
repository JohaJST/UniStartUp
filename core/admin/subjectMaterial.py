from django.contrib import admin
from modeltranslation.admin import TranslationTabularInline
from django.db.models import Count

from core.models import Instruction, Subject, TopicMaterial, TrackSubject

from .base import BaseModelAdmin, TranslatedModelAdmin


class TopicMaterialInline(admin.TabularInline):
    model = TopicMaterial
    extra = 1
    fields = ("language", "youtube_url", "video_count", "book_pdf")
    show_change_link = True


class InstructionInline(admin.TabularInline):
    model = Instruction
    extra = 2
    fields = ("num", "title", "desc")
    ordering = ("num", "id")


@admin.register(Subject)
class SubjectAdmin(TranslatedModelAdmin):
    list_display = ("name", "materials_count", "tracks_count", "updated_at")
    search_fields = ("name",)
    inlines = (TopicMaterialInline,)

    fieldsets = (
        (None, {"fields": ("name", "icon")}),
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
                _materials_count=Count("materials", distinct=True),
                _tracks_count=Count("track_subjects", distinct=True),
            )
        )

    @admin.display(description="Материалов", ordering="_materials_count")
    def materials_count(self, obj: Subject) -> int:
        return obj._materials_count

    @admin.display(description="В программах", ordering="_tracks_count")
    def tracks_count(self, obj: Subject) -> int:
        return obj._tracks_count


@admin.register(TrackSubject)
class TrackSubjectAdmin(TranslatedModelAdmin):
    list_display = ("university_track", "subject", "avg_completion_time", "updated_at")
    list_filter = ("subject", "university_track__university")
    list_select_related = ("university_track", "university_track__university", "subject")
    search_fields = (
        "subject__name",
        "university_track__track_name",
        "university_track__university__name",
    )
    autocomplete_fields = ("university_track", "subject")

    fieldsets = (
        (
            "Связь программы и предмета",
            {
                "fields": ("university_track", "subject", "target_level", "goal_chip", "avg_completion_time", "order"),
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


@admin.register(TopicMaterial)
class TopicMaterialAdmin(BaseModelAdmin):
    list_display = ("subject", "language", "youtube_link", "pdf_link", "instructions_count")
    list_filter = ("language", "subject")
    list_select_related = ("subject",)
    search_fields = ("subject__name", "language")
    autocomplete_fields = ("subject",)
    inlines = (InstructionInline,)

    fieldsets = (
        (
            "Учебный материал",
            {
                "fields": ("subject", "language", "youtube_url", "video_count", "video_desc", "book_pdf", "pdf_desc"),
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
            .annotate(_instructions_count=Count("instructions"))
        )

    @admin.display(description="YouTube")
    def youtube_link(self, obj: TopicMaterial) -> str:
        return self.render_link(obj.youtube_url, "Видео")

    @admin.display(description="PDF")
    def pdf_link(self, obj: TopicMaterial) -> str:
        return self.render_link(obj.book_pdf.url if obj.book_pdf else None, "Скачать PDF")

    @admin.display(description="Инструкций", ordering="_instructions_count")
    def instructions_count(self, obj: TopicMaterial) -> int:
        return obj._instructions_count


@admin.register(Instruction)
class InstructionAdmin(BaseModelAdmin):
    list_display = ("short_text", "num", "topic_material", "created_at")
    list_filter = ("topic_material__subject", "topic_material__language")
    list_select_related = ("topic_material", "topic_material__subject")
    search_fields = ("title", "desc", "topic_material__subject__name")
    autocomplete_fields = ("topic_material",)

    fieldsets = (
        (None, {"fields": ("topic_material", "num", "title", "desc")}),
        (
            "Служебная информация",
            {
                "classes": ("collapse",),
                "fields": ("created_at", "updated_at"),
            },
        ),
    )

    @admin.display(description="Текст инструкции")
    def short_text(self, obj: Instruction) -> str:
        return obj.title[:80] + ("..." if len(obj.title) > 80 else "")