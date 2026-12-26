"""
Импорт и экспорт данных в админке (django-import-export).

Что здесь:
- Resource для каждой модели собирается автоматически (resource_for): колонки uz/ru/en у
  переводимых полей (name_uz, name_ru, name_en), а не «текущий язык»;
- связи FK/M2M выгружаются понятными ключами («Университет | Программа»), а не только id;
  при импорте принимается и такой ключ, и обычный числовой id;
- файлы/картинки выгружаются путём внутри media и при импорте принимаются только как
  путь к уже загруженному файлу (новые файлы грузятся через форму в админке);
- форматы CSV/XLSX/JSON; в CSV/XLSX значения, похожие на формулу, экранируются;
- безопасность: только superuser, проверка типа и размера файла.
"""

from __future__ import annotations

import io
import posixpath
import re
import zipfile

import tablib
from django import forms
from django.core.files.storage import default_storage
from django.db import models
from django.db.models import Q
from import_export import fields, resources, widgets
from import_export.admin import ExportActionMixin, ImportExportMixin
from import_export.formats import base_formats
from import_export.forms import ImportForm
from modeltranslation.translator import NotRegistered, translator

MAX_IMPORT_FILE_BYTES = 5 * 1024 * 1024  # 5 МБ: справочник на тысячи строк занимает ~1 МБ
MAX_XLSX_UNPACKED_BYTES = 50 * 1024 * 1024  # защита от «zip-бомбы»
MAX_IMPORT_ROWS = 20000
ALLOWED_IMPORT_EXTENSIONS = ("csv", "xlsx", "json")
NK_SEP = " | "  # разделитель частей естественного ключа
M2M_SEP = "; "

# Порядок загрузки: сначала то, на что ссылаются другие.
IMPORT_ORDER = (
    "Направления", "Университеты", "Предметы", "Темы вопросов", "Факультеты", "Профессии направления",
    "Программы обучения", "Вступительные экзамены", "Правила предметов на экзамене", "Предметы программ",
    "Учебные материалы", "Инструкции", "Пробные тесты", "Вопросы тестов", "Варианты ответов",
    "Анализ Шаги Ответа", "Заявки",
)

# ───────────────────────── экранирование формул ─────────────────────────

_FORMULA_START = ("=", "+", "-", "@", "\t", "\r")
_ESCAPED_RE = re.compile(r"^'(?=[=+\-@\t\r])")


def escape_formula(value):
    """Строка, которую Excel/LibreOffice примут за формулу, получает ведущий апостроф."""
    if isinstance(value, str) and value.startswith(_FORMULA_START):
        return "'" + value
    return value


def unescape_formula(value):
    """Обратное действие при импорте: «'+998 …» -> «+998 …»."""
    if isinstance(value, str):
        return _ESCAPED_RE.sub("", value, count=1)
    return value


def _escape_dataset(dataset: tablib.Dataset) -> tablib.Dataset:
    rows = [[escape_formula(cell) for cell in row] for row in dataset]
    out = tablib.Dataset(headers=dataset.headers)
    for row in rows:
        out.append(row)
    return out


class _SafeSpreadsheetMixin:
    def export_data(self, dataset, **kwargs):
        return super().export_data(_escape_dataset(dataset), **kwargs)


class SafeCSV(_SafeSpreadsheetMixin, base_formats.CSV):
    """CSV в UTF-8 с BOM: Excel правильно открывает кириллицу и узбекские буквы."""

    def export_data(self, dataset, **kwargs):
        data = super().export_data(dataset, **kwargs)
        text = data.decode("utf-8") if isinstance(data, bytes) else data
        return "﻿" + text


class SafeXLSX(_SafeSpreadsheetMixin, base_formats.XLSX):
    pass


SAFE_FORMATS = [SafeCSV, SafeXLSX, base_formats.JSON]

# ───────────────────────── естественные ключи ─────────────────────────


def _first(obj, field: str) -> str:
    """Значение поля на ru, иначе uz, иначе en (для стабильной выгрузки, не зависит от языка запроса)."""
    for lang in ("ru", "uz", "en"):
        v = getattr(obj, f"{field}_{lang}", None)
        if v:
            return str(v)
    return str(getattr(obj, field, "") or "")


def _by_name(model, field="name"):
    def lookup(parts):
        (value,) = parts
        return model.objects.filter(
            Q(**{f"{field}_ru": value}) | Q(**{f"{field}_uz": value}) | Q(**{f"{field}_en": value})
        )

    return lookup


def _pair(model, parent_attr, parent_model, field):
    def lookup(parts):
        parent, value = parts
        parents = _by_name(parent_model)((parent,))
        return model.objects.filter(**{f"{parent_attr}__in": parents}).filter(
            Q(**{f"{field}_ru": value}) | Q(**{f"{field}_uz": value}) | Q(**{f"{field}_en": value})
        )

    return lookup


def _natural_keys():
    from core.models import (
        Direction, EntranceExam, Faculty, QuestionTopic, SampleTest, Subject, TopicMaterial,
        University, UniversityTrack,
    )

    def material_lookup(parts):
        subject, lang = parts
        return TopicMaterial.objects.filter(subject__in=_by_name(Subject)((subject,)), language=lang)

    return {
        Direction: (1, lambda o: [_first(o, "name")], _by_name(Direction)),
        University: (1, lambda o: [_first(o, "name")], _by_name(University)),
        Subject: (1, lambda o: [_first(o, "name")], _by_name(Subject)),
        QuestionTopic: (1, lambda o: [_first(o, "name")], _by_name(QuestionTopic)),
        EntranceExam: (1, lambda o: [_first(o, "name")], _by_name(EntranceExam)),
        Faculty: (2, lambda o: [_first(o.university, "name"), _first(o, "name")],
                  _pair(Faculty, "university", University, "name")),
        UniversityTrack: (2, lambda o: [_first(o.university, "name"), _first(o, "track_name")],
                          _pair(UniversityTrack, "university", University, "track_name")),
        TopicMaterial: (2, lambda o: [_first(o.subject, "name"), o.language], material_lookup),
        SampleTest: (2, lambda o: [_first(o.entrance_exam, "name"), _first(o, "title")],
                     _pair(SampleTest, "entrance_exam", EntranceExam, "title")),
    }


_NK_CACHE: dict = {}


def natural_key_spec(model):
    if not _NK_CACHE:
        _NK_CACHE.update(_natural_keys())
    return _NK_CACHE.get(model)


def natural_label(obj) -> str:
    spec = natural_key_spec(type(obj))
    if spec is None:
        return str(obj.pk)
    return NK_SEP.join(spec[1](obj))


def resolve_natural(model, value: str):
    """Находит запись по числовому id или по естественному ключу; понятная ошибка, если не нашли/неоднозначно."""
    value = str(value).strip()
    verbose = model._meta.verbose_name
    if value.isdigit():
        obj = model.objects.filter(pk=int(value)).first()
        if obj is None:
            raise ValueError(f"{verbose}: нет записи с id={value}")
        return obj
    spec = natural_key_spec(model)
    if spec is None:
        raise ValueError(f"{verbose}: укажите числовой id (получили «{value}»)")
    size, _label, lookup = spec
    parts = value.split(NK_SEP)
    if len(parts) != size:
        raise ValueError(f"{verbose}: ожидается формат «{NK_SEP.join(['…'] * size)}», получили «{value}»")
    found = list(lookup([p.strip() for p in parts])[:2])
    if not found:
        raise ValueError(
            f"{verbose}: «{value}» не найден. Импортируйте сначала связанный раздел или проверьте написание."
        )
    if len(found) > 1:
        raise ValueError(f"{verbose}: «{value}» неоднозначно, укажите числовой id")
    return found[0]


class NaturalForeignKeyWidget(widgets.ForeignKeyWidget):
    def clean(self, value, row=None, **kwargs):
        if value in (None, ""):
            return None
        return resolve_natural(self.model, value)

    def render(self, value, obj=None, **kwargs):
        return "" if value is None else natural_label(value)


class NaturalManyToManyWidget(widgets.ManyToManyWidget):
    def clean(self, value, row=None, **kwargs):
        if value in (None, ""):
            return self.model.objects.none()
        ids = [resolve_natural(self.model, part).pk for part in str(value).split(";") if part.strip()]
        return self.model.objects.filter(pk__in=ids)

    def render(self, value, obj=None, **kwargs):
        return M2M_SEP.join(natural_label(o) for o in value.all())


class NullTextWidget(widgets.CharWidget):
    """Для полей null=True: пустая ячейка = NULL (как в БД), а не «», иначе каждая строка выглядела бы изменённой."""

    def clean(self, value, row=None, **kwargs):
        value = super().clean(value, row=row, **kwargs)
        return value if value not in ("", None) else None


class SafePathWidget(widgets.CharWidget):
    """Файл/картинка: только путь к уже лежащему в media файлу, без «..» и абсолютных путей."""

    def clean(self, value, row=None, **kwargs):
        value = super().clean(value, row=row, **kwargs)
        if not value:
            return ""
        value = str(value).strip()
        norm = posixpath.normpath(value)
        if value.startswith(("/", "\\")) or ".." in value.split("/") or "\\" in value or norm != value:
            raise ValueError(f"Недопустимый путь к файлу: «{value}»")
        if not default_storage.exists(value):
            raise ValueError(
                f"Файл «{value}» не найден в media. Загрузите его в админке, затем укажите его путь."
            )
        return value

    def render(self, value, obj=None, **kwargs):
        return getattr(value, "name", value) or ""


# ───────────────────────── Resource ─────────────────────────

_SKIP_FIELDS = {"created_at", "updated_at", "seed_ref"}


class BaseResource(resources.ModelResource):
    def before_import(self, dataset, **kwargs):
        if len(dataset) > MAX_IMPORT_ROWS:
            raise ValueError(f"Слишком много строк: {len(dataset)} (максимум {MAX_IMPORT_ROWS}).")
        return super().before_import(dataset, **kwargs)

    def before_import_row(self, row, **kwargs):
        for key, value in list(row.items()):
            row[key] = unescape_formula(value)
        return super().before_import_row(row, **kwargs)

    def filter_export(self, queryset, **kwargs):
        fks = [f.name for f in self._meta.model._meta.concrete_fields if f.is_relation]
        if fks:
            queryset = queryset.select_related(*fks)
        for m2m in self._meta.model._meta.many_to_many:
            if m2m.name in self.fields:
                queryset = queryset.prefetch_related(m2m.name)
        return super().filter_export(queryset, **kwargs)


_RESOURCE_CACHE: dict = {}


def resource_for(model):
    if model in _RESOURCE_CACHE:
        return _RESOURCE_CACHE[model]
    try:
        translated = set(translator.get_options_for_model(model).get_field_names())
    except NotRegistered:
        translated = set()

    names, custom = [], {}
    for f in model._meta.get_fields():
        if f.auto_created and not f.concrete:
            continue  # обратные связи
        if f.name in _SKIP_FIELDS or f.name in translated:
            continue  # «name» без языка не нужен: есть name_uz/name_ru/name_en
        if f.many_to_many:
            if not f.remote_field.through._meta.auto_created:
                continue  # M2M через промежуточную модель выгружается её собственным разделом
            custom[f.name] = fields.Field(
                attribute=f.name, column_name=f.name,
                widget=NaturalManyToManyWidget(f.related_model, separator=";"),
            )
        elif f.is_relation:
            custom[f.name] = fields.Field(
                attribute=f.name, column_name=f.name, widget=NaturalForeignKeyWidget(f.related_model),
            )
        elif isinstance(f, models.FileField):  # включает ImageField
            custom[f.name] = fields.Field(attribute=f.name, column_name=f.name, widget=SafePathWidget())
        elif f.null and isinstance(f, (models.CharField, models.TextField)):
            custom[f.name] = fields.Field(attribute=f.name, column_name=f.name, widget=NullTextWidget())
        names.append(f.name)

    resource = resources.modelresource_factory(
        model,
        resource_class=BaseResource,
        meta_options={
            "fields": tuple(names),
            "export_order": tuple(names),
            "import_id_fields": ("id",),
            "clean_model_instances": True,
            "skip_unchanged": True,
            "report_skipped": True,
        },
        custom_fields=custom,
    )
    _RESOURCE_CACHE[model] = resource
    return resource


# ───────────────────────── форма импорта и админка ─────────────────────────


class SafeImportForm(ImportForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["import_file"].help_text = (
            f"CSV, XLSX или JSON, до {MAX_IMPORT_FILE_BYTES // (1024 * 1024)} МБ. "
            "Строка с пустым id создаёт запись, с id — обновляет. "
            "Связи пишите так же, как в экспорте («Университет | Программа») или числовым id. "
            "Порядок загрузки: " + " → ".join(IMPORT_ORDER) + "."
        )

    def clean_import_file(self):
        f = self.cleaned_data["import_file"]
        ext = f.name.rsplit(".", 1)[-1].lower() if "." in f.name else ""
        if ext not in ALLOWED_IMPORT_EXTENSIONS:
            raise forms.ValidationError("Допустимы только файлы .csv, .xlsx и .json.")
        if f.size > MAX_IMPORT_FILE_BYTES:
            raise forms.ValidationError(f"Файл больше {MAX_IMPORT_FILE_BYTES // (1024 * 1024)} МБ.")
        head = f.read(4096)
        f.seek(0)
        if ext == "xlsx":
            try:
                with zipfile.ZipFile(io.BytesIO(f.read())) as z:
                    infos = z.infolist()
                    if len(infos) > 200 or sum(i.file_size for i in infos) > MAX_XLSX_UNPACKED_BYTES:
                        raise forms.ValidationError("Файл XLSX слишком большой после распаковки.")
                    if "xl/workbook.xml" not in z.namelist():
                        raise forms.ValidationError("Это не таблица XLSX.")
            except zipfile.BadZipFile:
                raise forms.ValidationError("Это не таблица XLSX.")
            finally:
                f.seek(0)
        elif ext == "json":
            if head.lstrip(b"\xef\xbb\xbf \t\r\n")[:1] not in (b"[", b"{"):
                raise forms.ValidationError("Это не JSON-файл.")
        elif b"\x00" in head:
            raise forms.ValidationError("Это не текстовый CSV-файл.")
        return f


class SuperuserImportExportMixin(ImportExportMixin, ExportActionMixin):
    """Импорт/экспорт для любой админки: только superuser, свой Resource на модель, безопасные форматы."""

    formats = SAFE_FORMATS
    import_formats = SAFE_FORMATS
    export_formats = SAFE_FORMATS
    import_form_class = SafeImportForm
    from_encoding = "utf-8-sig"  # CSV с BOM из Excel и без него

    def get_resource_classes(self, request):
        return [resource_for(self.model)]

    def has_import_permission(self, request):
        return bool(request.user.is_active and request.user.is_superuser)

    def has_export_permission(self, request):
        return bool(request.user.is_active and request.user.is_superuser)
