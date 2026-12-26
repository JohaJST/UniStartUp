from django.contrib import admin

from .subjectMaterial import (
    InstructionAdmin,
    SubjectAdmin,
    TopicMaterialAdmin,
    TrackSubjectAdmin,
)
from .lead import LeadAdmin
from .log import ActionLogAdmin
from .exam import EntranceExamAdmin, ExamSubjectRuleAdmin
from .testing import AnalizStepsAdmin, QuestionTopicAdmin, SampleAnswerAdmin, SampleQuestionAdmin, SampleTestAdmin
from .university import DirectionAdmin, DirectionJobAdmin, FacultyAdmin, UniversityAdmin, UniversityTrackAdmin

admin.site.site_header = "Uni StartUp — Панель управления"
admin.site.site_title = "Uni StartUp Admin"
admin.site.index_title = "Управление контентом и экзаменами"

__all__ = [
    "DirectionAdmin",
    "DirectionJobAdmin",
    "FacultyAdmin",
    "UniversityAdmin",
    "UniversityTrackAdmin",
    "SubjectAdmin",
    "TrackSubjectAdmin",
    "TopicMaterialAdmin",
    "InstructionAdmin",
    "EntranceExamAdmin",
    "ExamSubjectRuleAdmin",
    "SampleTestAdmin",
    "SampleQuestionAdmin",
    "SampleAnswerAdmin",
    "AnalizStepsAdmin",
    "QuestionTopicAdmin",
    "LeadAdmin",
    "ActionLogAdmin",
]