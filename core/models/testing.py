from django.db import models

from core.fields import UploadImageField

from .base import SeedRefMixin, TimeStampedModel


class SampleTest(SeedRefMixin, TimeStampedModel):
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


class QuestionTopic(SeedRefMixin, TimeStampedModel):
    name = models.CharField("Тема", max_length=255)
    icon = models.CharField("Иконка (символ или HTML)", max_length=100, null=True, blank=True)

    class Meta:
        db_table = "question_topic"
        verbose_name = "Тема вопроса"
        verbose_name_plural = "Темы вопросов"

    def __str__(self) -> str:
        return self.name


class SampleQuestion(SeedRefMixin, TimeStampedModel):
    topic = models.ForeignKey(
        QuestionTopic,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="questions",
        verbose_name="Тема",
    )
    sample_test = models.ForeignKey(
        SampleTest,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    order = models.PositiveSmallIntegerField("Порядок", default=0, help_text="Порядок вопроса в тесте (меньше — раньше).")
    text = models.TextField()
    img = UploadImageField(
        upload_to="tests/questions/",
        max_length=500,
        null=True,
        blank=True
    )

    class Meta:
        db_table = "sample_question"
        ordering = ("sample_test", "order", "id")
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
    img = UploadImageField(
        upload_to="tests/answers/",
        max_length=500,
        null=True,
        blank=True
    )
    order = models.PositiveSmallIntegerField("Порядок", default=0)
    is_correct = models.BooleanField(default=False)
    analiz = models.TextField(null=True, blank=True)
    why = models.TextField("Почему (для неверного варианта)", null=True, blank=True)

    class Meta:
        db_table = "sample_answer"
        ordering = ("sample_question", "order", "id")
        verbose_name = "Вариант ответа"
        verbose_name_plural = "Варианты ответов"

    def __str__(self) -> str:
        return f"Ответ #{self.id} к вопросу #{self.sample_question_id}"

class Analiz_Steps(TimeStampedModel):
    question = models.ForeignKey(
        SampleQuestion,
        on_delete=models.CASCADE,
        related_name="steps",
        verbose_name="Вопрос",
    )
    step_num = models.SmallIntegerField()
    text = models.TextField()
    math = models.TextField("Формула (TeX)", null=True, blank=True)
    img = UploadImageField(upload_to="tests/steps/", max_length=500, null=True, blank=True)

    class Meta:
        db_table = "sample_analiz_steps"
        ordering = ("question", "step_num")
        verbose_name = "Анализ Шаги Ответа"
        verbose_name_plural = "Анализ Шаги Ответа"

    def __str__(self) -> str:
        return f"Шаг {self.step_num} (вопрос #{self.question_id})"
