"""Проверки загружаемых через админку файлов (тип). Размер не ограничиваем."""

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator

# SVG разрешён: админка доверенная, а отдаётся /media/ безопасно
# (nginx: CSP «default-src 'none'; sandbox», см. docs/DEPLOY.md), в <img> скрипты SVG не исполняются.
validate_image_extension = FileExtensionValidator(["jpg", "jpeg", "png", "webp", "gif", "avif", "svg"])
validate_pdf_extension = FileExtensionValidator(["pdf"])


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


PDF_VALIDATORS = [validate_pdf_extension, validate_pdf_signature]
