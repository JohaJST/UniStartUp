"""
Переводы динамических данных из БД (django-modeltranslation).

Для каждого поля ниже modeltranslation добавляет колонки <поле>_uz, <поле>_ru,
<поле>_en. Обращение к самому полю (direction.name, university.desc …)
автоматически возвращает значение на текущем языке запроса, а если перевода
нет — на языке из MODELTRANSLATION_FALLBACK_LANGUAGES (uz -> ru -> en).

Не переводим: имена собственные в URL, файлы, числа, TopicMaterial
(у материала есть своё поле language — это язык самого учебного материала).
"""

from modeltranslation.translator import TranslationOptions, register

from core.models import (
    Analiz_Steps,
    Direction,
    EntranceExam,
    Faculty,
    Instruction,
    SampleAnswer,
    SampleQuestion,
    SampleTest,
    Subject,
    TrackSubject,
    University,
    UniversityTrack,
)


@register(Direction)
class DirectionTranslationOptions(TranslationOptions):
    fields = ("name", "desc", "jobs")


@register(University)
class UniversityTranslationOptions(TranslationOptions):
    fields = ("name", "desc", "location")


@register(Faculty)
class FacultyTranslationOptions(TranslationOptions):
    fields = ("name", "desc")


@register(UniversityTrack)
class UniversityTrackTranslationOptions(TranslationOptions):
    fields = ("track_name", "desc", "statistics", "achievements")


@register(Subject)
class SubjectTranslationOptions(TranslationOptions):
    fields = ("name",)


@register(TrackSubject)
class TrackSubjectTranslationOptions(TranslationOptions):
    fields = ("target_level", "avg_completion_time")


@register(Instruction)
class InstructionTranslationOptions(TranslationOptions):
    fields = ("text",)


@register(EntranceExam)
class EntranceExamTranslationOptions(TranslationOptions):
    fields = ("name", "desc")


@register(SampleTest)
class SampleTestTranslationOptions(TranslationOptions):
    fields = ("title", "desc")


@register(SampleQuestion)
class SampleQuestionTranslationOptions(TranslationOptions):
    fields = ("text",)


@register(SampleAnswer)
class SampleAnswerTranslationOptions(TranslationOptions):
    fields = ("text", "analiz")


@register(Analiz_Steps)
class AnalizStepsTranslationOptions(TranslationOptions):
    fields = ("text",)
