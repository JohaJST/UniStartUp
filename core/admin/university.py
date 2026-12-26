from django.contrib import admin
from modeltranslation.admin import TranslationTabularInline
from django.db.models import Count

from core.models import Direction, DirectionJob, EntranceExam, Faculty, TrackSubject, University, UniversityTrack

from .base import TranslatedModelAdmin


class TrackSubjectInline(TranslationTabularInline):
    model = TrackSubject
    extra = 1
    autocomplete_fields = ("subject",)
    fields = ("subject", "target_level", "goal_chip", "avg_completion_time", "order")


class EntranceExamInline(admin.TabularInline):
    """Экзамены программы (M2M: один экзамен может быть общим для многих программ)."""

    model = EntranceExam.university_tracks.through
    extra = 0
    autocomplete_fields = ("entranceexam",)
    verbose_name = "Вступительный экзамен"
    verbose_name_plural = "Вступительные экзамены"


class DirectionJobInline(TranslationTabularInline):
    model = DirectionJob
    extra = 1
    fields = ("name", "order")


class FacultyInline(TranslationTabularInline):
    model = Faculty
    extra = 0
    fields = ("name", "order")
    show_change_link = True


@admin.register(Faculty)
class FacultyAdmin(TranslatedModelAdmin):
    list_display = ("name", "university", "order", "tracks_count", "updated_at")
    list_display_links = ("name",)
    list_editable = ("order",)
    list_filter = ("university",)
    list_select_related = ("university",)
    search_fields = ("name", "university__name")
    autocomplete_fields = ("university",)
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Основная информация", {"fields": ("university", "name", "desc", "order")}),
        ("Служебная информация", {"classes": ("collapse",), "fields": ("created_at", "updated_at")}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_tracks_count=Count("tracks"))

    @admin.display(description="Программ", ordering="_tracks_count")
    def tracks_count(self, obj: Faculty) -> int:
        return obj._tracks_count


@admin.register(DirectionJob)
class DirectionJobAdmin(TranslatedModelAdmin):
    list_display = ("name", "direction", "order")
    list_editable = ("order",)
    list_filter = ("direction",)
    list_select_related = ("direction",)
    search_fields = ("name", "direction__name")
    autocomplete_fields = ("direction",)
    fields = ("direction", "name", "order", "created_at", "updated_at")


@admin.register(Direction)
class DirectionAdmin(TranslatedModelAdmin):
    list_display = ("logo_thumb", "name", "category", "short_desc", "tracks_count", "updated_at")
    list_display_links = ("logo_thumb", "name")
    list_filter = ("category",)
    search_fields = ("name", "short_desc", "desc", "jobs__name")
    readonly_fields = ("logo_preview", "bg_preview", "created_at", "updated_at")
    inlines = (DirectionJobInline,)

    fieldsets = (
        (
            "Основная информация",
            {
                "fields": ("name", "short_desc", "desc", "category", "icon"),
            },
        ),
        (
            "Изображения",
            {
                "fields": ("logo", "logo_preview", "bg_img", "bg_preview"),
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
        return super().get_queryset(request).annotate(_tracks_count=Count("tracks"))

    @admin.display(description="Лого")
    def logo_thumb(self, obj: Direction) -> str:
        return self.render_image(obj.logo, height=36)

    @admin.display(description="Текущий логотип")
    def logo_preview(self, obj: Direction) -> str:
        return self.render_image(obj.logo, height=110)

    @admin.display(description="Текущий фон")
    def bg_preview(self, obj: Direction) -> str:
        return self.render_image(obj.bg_img, height=140)

    @admin.display(description="Программ", ordering="_tracks_count")
    def tracks_count(self, obj: Direction) -> int:
        return obj._tracks_count


@admin.register(University)
class UniversityAdmin(TranslatedModelAdmin):
    list_display = (
        "logo_thumb",
        "name",
        "short_name",
        "location",
        "phone",
        "website_link",
        "tracks_count",
        "updated_at",
    )
    list_display_links = ("logo_thumb", "name")
    search_fields = ("name", "short_name", "country", "location")
    readonly_fields = ("logo_preview", "bg_preview", "created_at", "updated_at")
    inlines = (FacultyInline,)

    fieldsets = (
        (
            "Основная информация",
            {
                "fields": ("name", "short_name", "country", "location", "phone", "website_url", "students_count", "desc"),
            },
        ),
        (
            "Изображения",
            {
                "fields": ("logo", "logo_preview", "bg", "bg_preview"),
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
        return super().get_queryset(request).annotate(_tracks_count=Count("tracks"))

    @admin.display(description="Лого")
    def logo_thumb(self, obj: University) -> str:
        return self.render_image(obj.logo, height=36)

    @admin.display(description="Текущий логотип")
    def logo_preview(self, obj: University) -> str:
        return self.render_image(obj.logo, height=110)

    @admin.display(description="Текущий фон")
    def bg_preview(self, obj: University) -> str:
        return self.render_image(obj.bg, height=140)

    @admin.display(description="Сайт")
    def website_link(self, obj: University) -> str:
        return self.render_link(obj.website_url, "Сайт")

    @admin.display(description="Программ", ordering="_tracks_count")
    def tracks_count(self, obj: University) -> int:
        return obj._tracks_count


@admin.register(UniversityTrack)
class UniversityTrackAdmin(TranslatedModelAdmin):
    list_display = (
        "bg_thumb",
        "track_name",
        "university",
        "faculty",
        "direction",
        "foundation_years",
        "bachelor_years",
    )
    list_display_links = ("bg_thumb", "track_name")
    list_filter = ("university", "faculty", "direction", "bachelor_years", "foundation_years")
    list_select_related = ("university", "faculty", "direction")
    search_fields = (
        "track_name", "university__name", "university__short_name", "faculty__name", "direction__name",
    )
    autocomplete_fields = ("university", "faculty", "direction")
    readonly_fields = ("bg_preview", "created_at", "updated_at")
    inlines = (TrackSubjectInline, EntranceExamInline)

    fieldsets = (
        (
            "Привязка и название",
            {
                "fields": ("university", "faculty", "direction", "track_name"),
            },
        ),
        (
            "Длительность обучения",
            {
                "fields": ("foundation_years", "bachelor_years"),
            },
        ),
        (
            "Описание",
            {
                "fields": ("desc",),
            },
        ),
        (
            "Обложка",
            {
                "fields": ("bg_img", "bg_preview"),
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

    @admin.display(description="Фон")
    def bg_thumb(self, obj: UniversityTrack) -> str:
        return self.render_image(obj.bg_img, height=36)

    @admin.display(description="Текущая обложка")
    def bg_preview(self, obj: UniversityTrack) -> str:
        return self.render_image(obj.bg_img, height=140)