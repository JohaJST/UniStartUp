from django.db import models

from core.validators import PDF_VALIDATORS

from .base import TimeStampedModel


class Subject(TimeStampedModel):
    class Icon(models.TextChoices):
        CALC = "calc", "Математика"
        ATOM = "atom", "Физика"
        LANG = "lang", "Язык"
        BRAIN = "brain", "Логика"

    name = models.CharField(max_length=255)
    icon = models.CharField("Иконка", max_length=30, choices=Icon.choices, default=Icon.CALC)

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
    target_level = models.CharField(max_length=255, null=True, blank=True)
    goal_chip = models.CharField("Цель (бейдж)", max_length=100, null=True, blank=True)
    avg_completion_time = models.CharField(max_length=100, null=True, blank=True)
    order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        db_table = "track_subject"
        verbose_name = "Предмет программы"
        verbose_name_plural = "Предметы программ"
        ordering = ("university_track", "order", "id")
        constraints = [
            models.UniqueConstraint(
                fields=("university_track", "subject"),
                name="uniq_subject_per_track",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.university_track} — {self.subject.name}"


class TopicMaterial(TimeStampedModel):
    class Language(models.TextChoices):
        UZ = "uz", "O'zbekcha"
        RU = "ru", "Русский"
        EN = "en", "English"

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="materials",
    )
    language = models.CharField(max_length=2, choices=Language.choices)
    youtube_url = models.URLField(max_length=500, null=True, blank=True)
    video_count = models.PositiveSmallIntegerField("Видео (шт.)", null=True, blank=True)
    video_desc = models.TextField("Описание видео", null=True, blank=True)
    pdf_desc = models.TextField("Описание PDF", null=True, blank=True)
    book_url = models.URLField("Ссылка на книгу", max_length=500, null=True, blank=True)
    book_pdf = models.FileField(
        upload_to="materials/books/",
        max_length=500,
        null=True,
        blank=True,
        validators=PDF_VALIDATORS,
    )

    class Meta:
        db_table = "topic_material"
        verbose_name = "Учебный материал"
        verbose_name_plural = "Учебные материалы"
        constraints = [
            models.UniqueConstraint(
                fields=("subject", "language"),
                name="uniq_material_language_per_subject",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.subject.name} ({self.language})"


class Instruction(TimeStampedModel):
    topic_material = models.ForeignKey(
        TopicMaterial,
        on_delete=models.CASCADE,
        related_name="instructions",
    )
    title = models.CharField("Заголовок шага", max_length=255)
    desc = models.TextField("Описание шага", null=True, blank=True)
    num = models.SmallIntegerField(default=0)

    class Meta:
        db_table = "instructions"
        verbose_name = "Инструкция"
        verbose_name_plural = "Инструкции"
        ordering = ("topic_material", "num", "id")

    def __str__(self) -> str:
        return self.title[:50]
