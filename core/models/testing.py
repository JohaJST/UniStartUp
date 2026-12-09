from django.db import models

from .base import TimeStampedModel


class SampleTest(TimeStampedModel):
    entrance_exam = models.ForeignKey(
        "core.EntranceExam",
        on_delete=models.CASCADE,
        related_name="sample_tests",
    )
    title = models.CharField(max_length=255)
    desc = models.TextField(null=True, blank=True)

    class Meta:
        db_table = "sample_test"
        verbose_name = "Пробный тест"
        verbose_name_plural = "Пробные тесты"

    def __str__(self) -> str:
        return self.title


class SampleQuestion(TimeStampedModel):
    sample_test = models.ForeignKey(
        SampleTest,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    text = models.TextField()
    img = models.ImageField(
        upload_to="tests/questions/",
        max_length=500,
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "sample_question"
        verbose_name = "Вопрос теста"
        verbose_name_plural = "Вопросы тестов"

    def __str__(self) -> str:
        return f"Вопрос #{self.id} ({self.sample_test.title})"


class SampleAnswer(TimeStampedModel):
    sample_question = models.ForeignKey(
        SampleQuestion,
        on_delete=models.CASCADE,
        related_name="answers",
    )
    text = models.TextField()
    img = models.ImageField(
        upload_to="tests/answers/",
        max_length=500,
        null=True,
        blank=True,
    )
    is_correct = models.BooleanField(default=False)
    analiz = models.CharField(max_length=255)

    class Meta:
        db_table = "sample_answer"
        verbose_name = "Вариант ответа"
        verbose_name_plural = "Варианты ответов"

    def __str__(self) -> str:
        return f"Ответ #{self.id} к вопросу #{self.sample_question_id}"

class Analiz_Steps(TimeStampedModel):
    step_num = models.SmallIntegerField()
    text = models.CharField(max_length=255)
    img = models.ImageField(null=True, blank=True)
    answer = models.ForeignKey(SampleAnswer, on_delete=models.CASCADE, related_name="analiz_steps")

    class Meta:
        db_table = "sample_analiz_steps"
        verbose_name = "Анализ Шаги Ответа"
        verbose_name_plural = "Анализ Шаги Ответа"

    def __str__(self) -> str:
        return f"Analiz {self.text}"