from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Q
from modeltranslation.admin import TabbedTranslationAdmin

from core.data_exchange import SuperuserImportExportMixin
from core.search import db_normalized, expand_search_fields, normalize


class BaseModelAdmin(SuperuserImportExportMixin, admin.ModelAdmin):
    readonly_fields = ("created_at", "updated_at")
    save_on_top = True

    def get_search_results(self, request, queryset, search_term):
        """
        Поиск по всем языковым колонкам (name_uz/name_ru/name_en, в т. ч. у связанных моделей),
        без учёта регистра (и для кириллицы), ё/е и апострофов o' o‘ oʻ. Несколько слов — «и».
        Работает и для автокомплита в формах (он берёт поиск из админки связанной модели).
        """
        fields = expand_search_fields(self.model, self.get_search_fields(request))
        tokens = normalize(search_term).split()
        if not fields or not tokens:
            return queryset, False
        aliases = {f"_search_{i}": db_normalized(path) for i, path in enumerate(fields)}
        queryset = queryset.alias(**aliases)
        for token in tokens:
            cond = Q()
            for name in aliases:
                cond |= Q(**{f"{name}__contains": token})
            queryset = queryset.filter(cond)
        return queryset, True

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
