"""Поле картинки, которое принимает и SVG (обычное ImageField проверяет файл через Pillow, а он SVG не читает)."""

from django import forms
from django.db import models

from core.validators import validate_image_extension


class _SvgFriendlyFormField(forms.ImageField):
    default_validators = [validate_image_extension]

    def to_python(self, data):
        name = getattr(data, "name", "") or ""
        if name.lower().endswith(".svg"):
            return forms.FileField.to_python(self, data)  # без проверки Pillow
        return super().to_python(data)


class UploadImageField(models.ImageField):
    # Стандартный валидатор расширений ImageField не знает SVG — заменяем своим.
    default_validators = [validate_image_extension]

    def formfield(self, **kwargs):
        kwargs.setdefault("form_class", _SvgFriendlyFormField)
        return super().formfield(**kwargs)
