from django.db import models

from .base import TimeStampedModel


class Lead(TimeStampedModel):
    """Заявка с формы «Prep Course» (имя и телефон)."""

    name = models.CharField("Имя", max_length=255)
    phone = models.CharField("Телефон", max_length=50)
    track = models.CharField("Трек", max_length=50, null=True, blank=True)
    is_processed = models.BooleanField("Обработана", default=False)

    class Meta:
        db_table = "lead"
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return f"{self.name} ({self.phone})"
