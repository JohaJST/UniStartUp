from django.db import models

from .base import TimeStampedModel


class Subject(TimeStampedModel):
    name = models.CharField(max_length=255)

    class Meta:
        db_table = "subject"
        verbose_name = "Предмет"
        verbose_name_plural = "Предметы"

    def __str__(self) -> str:
        return self.name


class TrackSubject(TimeStampedModel):
    university_track = models.ForeignKey(
        "core.UniversityTrack",
        on_delete=models.CASCADE,
        related_name="track_subjects",
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="track_subjects",
    )
    target_level = models.TextField(null=True, blank=True)
    avg_completion_time = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        db_table = "track_subject"
        verbose_name = "Предмет программы"
        verbose_name_plural = "Предметы программ"

    def __str__(self) -> str:
        return f"{self.university_track} — {self.subject.name}"


class TopicMaterial(TimeStampedModel):
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="materials",
    )
    language = models.CharField(max_length=50)
    youtube_url = models.URLField(max_length=500, null=True, blank=True)
    book_pdf = models.FileField(
        upload_to="materials/books/",
        max_length=500,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "topic_material"
        verbose_name = "Учебный материал"
        verbose_name_plural = "Учебные материалы"

    def __str__(self) -> str:
        return f"{self.subject.name} ({self.language})"


class Instruction(TimeStampedModel):
    topic_material = models.ForeignKey(
        TopicMaterial,
        on_delete=models.CASCADE,
        related_name="instructions",
    )
    text = models.CharField(max_length=255)
    num = models.SmallIntegerField(null=True, blank=True)
    class Meta:
        db_table = "instructions"
        verbose_name = "Инструкция"
        verbose_name_plural = "Инструкции"

    def __str__(self) -> str:
        return self.text[:50]