from django.contrib import admin

from .models import TelegramAdmin


@admin.register(TelegramAdmin)
class TelegramAdminAdmin(admin.ModelAdmin):
    """Список привязанных чатов. Удаление записи сразу отзывает доступ к боту."""

    list_display = ("user", "chat_id", "tg_username", "created_at")
    readonly_fields = ("user", "chat_id", "tg_username", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
