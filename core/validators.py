"""Проверки загружаемых через админку файлов (размер и тип)."""

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_PDF_BYTES = 50 * 1024 * 1024

# SVG намеренно не разрешён: внутри него может быть JavaScript.
validate_image_extension = FileExtensionValidator(["jpg", "jpeg", "png", "webp", "gif", "avif"])
validate_pdf_extension = FileExtensionValidator(["pdf"])


def validate_image_size(f):
    if f.size > MAX_IMAGE_BYTES:
        raise ValidationError("Картинка больше 5 МБ. Сожмите её перед загрузкой.")


def validate_pdf_size(f):
    if f.size > MAX_PDF_BYTES:
        raise ValidationError("PDF больше 50 МБ.")


def validate_pdf_signature(f):
    """Настоящий PDF начинается с «%PDF-»: расширение одно ничего не доказывает."""
    pos = f.tell() if hasattr(f, "tell") else 0
    try:
        f.seek(0)
        head = f.read(5)
    finally:
        f.seek(pos)
    if head != b"%PDF-":
        raise ValidationError("Файл не похож на PDF.")


IMAGE_VALIDATORS = [validate_image_extension, validate_image_size]
PDF_VALIDATORS = [validate_pdf_extension, validate_pdf_size, validate_pdf_signature]
