from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models

from .base import SeedRefMixin, TimeStampedModel


# Запасная длительность, только если в админке поле «Длительность» оставлено пустым.
DEFAULT_DURATION_MINUTES = 90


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

    def clean(self):
        super().clean()
        if self.correct_points is not None and self.correct_points <= 0:
            raise ValidationError({"correct_points": "Баллы за верный ответ должны быть больше нуля."})
        for f in ("penalty_points", "skip_points"):
            v = getattr(self, f)
            if v is not None and v < 0:
                raise ValidationError({f: "Укажите положительное число: оно вычитается из балла."
                                          if f == "penalty_points" else "Баллы не могут быть отрицательными."})

    @property
    def rules_total(self) -> int:
        """Сумма вопросов по правилам предметов (использует prefetch subject_rules, если он есть)."""
        return sum(r.questions_count for r in self.subject_rules.all())

    @property
    def questions_total(self) -> int | None:
        """Сколько вопросов в экзамене: поле «Всего вопросов», иначе сумма по предметам, иначе None."""
        return self.total_questions or self.rules_total or None

    @property
    def minutes(self) -> int:
        """Длительность в минутах: из БД, иначе DEFAULT_DURATION_MINUTES."""
        return self.duration_minutes or DEFAULT_DURATION_MINUTES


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
        ordering = ("pk",)
        verbose_name = "Правило предмета на экзамене"
        verbose_name_plural = "Правила предметов на экзамене"

    def __str__(self) -> str:
        return f"{self.entrance_exam.name}: {self.subject.name} ({self.questions_count})"