from django.contrib import admin
from django.utils.html import format_html
from modeltranslation.admin import TabbedTranslationAdmin


class BaseModelAdmin(admin.ModelAdmin):
    readonly_fields = ("created_at", "updated_at")
    save_on_top = True

    @staticmethod
    def render_image(image_field, height: int = 44) -> str:
        if not image_field:
            return "—"
        return format_html(
            '<img src="{}" style="height: {}px; width: auto; border-radius: 6px; object-fit: cover;" />',
            image_field.url,
            height,
        )

    @staticmethod
    def render_link(url: str | None, label: str = "Открыть") -> str:
        if not url:
            return "—"
        return format_html('<a href="{}" target="_blank" rel="noopener">{} ↗</a>', url, label)

class TranslatedModelAdmin(BaseModelAdmin, TabbedTranslationAdmin):
    """Админка для моделей из core/translation.py: поля uz / ru / en во вкладках."""
