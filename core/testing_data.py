"""Минимальные данные для тестов страниц, которые требуют записи в БД (?id=N)."""

from core.models import (Direction, EntranceExam, SampleAnswer, SampleQuestion, SampleTest, Subject, University,
                         UniversityTrack)


def make_site_data():
    """Направление, вуз и программа. Возвращает словарь с объектами."""
    d = Direction.objects.create(name="Dir", category="aniq", icon="it")
    u = University.objects.create(name="Uni", short_name="UNI", location="City", phone="+998 71 111 22 33",
                                  website_url="https://uni.example")
    t = UniversityTrack.objects.create(university=u, direction=d, track_name="Track", bachelor_years=4,
                                       bg_img="tracks/backgrounds/x.jpg")
    subj = Subject.objects.create(name="Subj", icon="calc")
    exam = EntranceExam.objects.create(name="Exam", correct_points=1, penalty_points="0.25", duration_minutes=90,
                                       total_questions=40)
    exam.university_tracks.add(t)
    test = SampleTest.objects.create(entrance_exam=exam, title="Sample")
    q = SampleQuestion.objects.create(sample_test=test, text="2+2?")
    SampleAnswer.objects.create(sample_question=q, text="4", order=0, is_correct=True)
    SampleAnswer.objects.create(sample_question=q, text="5", order=1, why="no")
    return {"exam": exam, "direction": d, "university": u, "track": t, "subject": subj}


def page_urls(data):
    return {
        "/direction-detail.html": f"/direction-detail.html?id={data['direction'].pk}",
        "/university-detail.html": f"/university-detail.html?id={data['university'].pk}",
        "/track-detail.html": f"/track-detail.html?id={data['track'].pk}",
        "/subject-language.html": f"/subject-language.html?subjectId={data['subject'].pk}&track={data['track'].pk}",
        "/subject-materials.html": f"/subject-materials.html?subjectId={data['subject'].pk}&track={data['track'].pk}",
    }
