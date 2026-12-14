"""Поле картинки, которое принимает и SVG (обычное ImageField проверяет файл через Pillow, а он SVG не читает)."""

from django import forms
from django.db import models
from django.db.models.fields.files import ImageFieldFile

from django.core.files.base import ContentFile

from core.imaging import optimize_image
from core.validators import validate_image_extension


class _SvgFriendlyFormField(forms.ImageField):
    default_validators = [validate_image_extension]

    def to_python(self, data):
        name = getattr(data, "name", "") or ""
        if name.lower().endswith(".svg"):
            return forms.FileField.to_python(self, data)  # без проверки Pillow
        return super().to_python(data)


class OptimizingImageFieldFile(ImageFieldFile):
    """Любое сохранение нового файла (админка, .save(), pre_save) проходит через оптимизацию."""

    def save(self, name, content, save=True):
        try:
            content.open("rb") if hasattr(content, "open") else None
            content.seek(0)
            raw = content.read()
            content.seek(0)
        except Exception:
            raw = None
        if raw:
            res = optimize_image(name, raw, prefer_lossless="logo" in self.field.upload_to)
            if res.changed:
                name, content = res.name, ContentFile(res.data, name=res.name)
        super().save(name, content, save)


class UploadImageField(models.ImageField):
    attr_class = OptimizingImageFieldFile

    # Стандартный валидатор расширений ImageField не знает SVG — заменяем своим.
    default_validators = [validate_image_extension]

    def formfield(self, **kwargs):
        kwargs.setdefault("form_class", _SvgFriendlyFormField)
        return super().formfield(**kwargs)

