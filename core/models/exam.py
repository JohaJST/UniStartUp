from decimal import Decimal

from django.db import models

from .base import SeedRefMixin, TimeStampedModel


class EntranceExam(SeedRefMixin, TimeStampedModel):
    university_tracks = models.ManyToManyField(
        "core.UniversityTrack",
        blank=True,
        related_name="entrance_exams",
        verbose_name="Программы",
        help_text="Один экзамен (и его пробные тесты) может быть общим для нескольких программ.",
    )
    name = models.CharField(max_length=255)
    desc = models.TextField(null=True, blank=True)
    correct_points = models.DecimalField(max_digits=5, decimal_places=2)
    penalty_points = models.DecimalField(max_digits=5, decimal_places=2)
    skip_points = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    duration_minutes = models.PositiveSmallIntegerField("Длительность (мин)", null=True, blank=True)
    total_questions = models.PositiveSmallIntegerField("Всего вопросов", null=True, blank=True)

    subjects = models.ManyToManyField(
        "core.Subject",
        through="core.ExamSubjectRule",
        related_name="entrance_exams",
    )

    class Meta:
        db_table = "entrance_exam"
        verbose_name = "Вступительный экзамен"
        verbose_name_plural = "Вступительные экзамены"

    def __str__(self) -> str:
        return self.name


class ExamSubjectRule(TimeStampedModel):
    entrance_exam = models.ForeignKey(
        EntranceExam,
        on_delete=models.CASCADE,
        related_name="subject_rules",
    )
    subject = models.ForeignKey(
        "core.Subject",
        on_delete=models.PROTECT,
        related_name="exam_rules",
    )
    questions_count = models.PositiveIntegerField()

    class Meta:
        db_table = "exam_subject_rule"
        verbose_name = "Правило предмета на экзамене"
        verbose_name_plural = "Правила предметов на экзамене"

    def __str__(self) -> str:
        return f"{self.entrance_exam.name}: {self.subject.name} ({self.questions_count})"