from django.contrib import admin
from django.contrib.admin.models import ADDITION, CHANGE, DELETION, LogEntry
from django.core.exceptions import PermissionDenied
from django.urls import NoReverseMatch
from django.utils.html import format_html

ACTION_LABELS = {ADDITION: "Добавил", CHANGE: "Изменил", DELETION: "Удалил"}
ACTION_COLORS = {ADDITION: "#1a7f37", CHANGE: "#9a6700", DELETION: "#cf222e"}


@admin.register(LogEntry)
class ActionLogAdmin(admin.ModelAdmin):
    """
    Общий журнал действий в админке: кто, когда и что добавил, изменил или удалил.
    Только для superuser и только чтение: записи создаёт сама админка, править их нельзя.
    """

    list_display = ("action_time", "user", "action", "content_type", "object_link", "what_changed")
    list_display_links = None
    list_filter = ("action_flag", "user", "content_type", "action_time")
    search_fields = ("object_repr", "change_message", "user__username", "user__first_name", "user__last_name")
    date_hierarchy = "action_time"
    list_per_page = 50
    list_select_related = ("user", "content_type")
    ordering = ("-action_time",)
    actions = None
    fields = ("action_time", "user", "action", "content_type", "object_link", "what_changed")
    readonly_fields = fields

    @admin.display(description="Действие", ordering="action_flag")
    def action(self, obj):
        return format_html(
            '<b style="color:{}">{}</b>', ACTION_COLORS.get(obj.action_flag, "inherit"), ACTION_LABELS.get(obj.action_flag, "?")
        )

    @admin.display(description="Запись", ordering="object_repr")
    def object_link(self, obj):
        # У удалённых записей ссылки нет: остаётся только название на момент удаления.
        if obj.is_deletion() or not obj.object_id:
            return obj.object_repr
        try:
            url = obj.get_admin_url()
        except NoReverseMatch:
            url = None
        return format_html('<a href="{}">{}</a>', url, obj.object_repr) if url else obj.object_repr

    @admin.display(description="Что изменено")
    def what_changed(self, obj):
        return obj.get_change_message() or "—"

    def _is_superuser(self, request):
        return bool(request.user.is_active and request.user.is_superuser)

    def has_module_permission(self, request):
        return self._is_superuser(request)

    def has_view_permission(self, request, obj=None):
        return self._is_superuser(request)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    # Удаление «разрешено» только для проверки при удалении пользователя: Django удаляет его записи
    # журнала каскадом и без этого отказал бы. Сами кнопки и страницы удаления ниже отключены.
    def has_delete_permission(self, request, obj=None):
        return self._is_superuser(request)

    def delete_view(self, request, object_id, extra_context=None):
        raise PermissionDenied

    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        extra_context = {**(extra_context or {}), "show_delete": False}
        return super().changeform_view(request, object_id, form_url, extra_context)
