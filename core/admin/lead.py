from django.contrib import admin

from core.models import Lead

from .base import BaseModelAdmin


@admin.register(Lead)
class LeadAdmin(BaseModelAdmin):
    list_display = ("name", "phone", "is_processed", "created_at")
    list_editable = ("is_processed",)
    list_filter = ("is_processed", "created_at")
    search_fields = ("name", "phone")
    fieldsets = (
        (None, {"fields": ("name", "phone", "is_processed")}),
        ("Служебная информация", {"classes": ("collapse",), "fields": ("created_at", "updated_at")}),
    )
