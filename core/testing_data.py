"""Минимальные данные для тестов страниц, которые требуют записи в БД (?id=N)."""

from core.models import Direction, Subject, University, UniversityTrack


def make_site_data():
    """Направление, вуз и программа. Возвращает словарь с объектами."""
    d = Direction.objects.create(name="Dir", category="aniq", icon="it")
    u = University.objects.create(name="Uni", short_name="UNI", location="City", phone="+998 71 111 22 33",
                                  website_url="https://uni.example")
    t = UniversityTrack.objects.create(university=u, direction=d, track_name="Track", bachelor_years=4,
                                       bg_img="tracks/backgrounds/x.jpg")
    subj = Subject.objects.create(name="Subj", icon="calc")
    return {"direction": d, "university": u, "track": t, "subject": subj}


def page_urls(data):
    return {
        "/direction-detail.html": f"/direction-detail.html?id={data['direction'].pk}",
        "/university-detail.html": f"/university-detail.html?id={data['university'].pk}",
        "/track-detail.html": f"/track-detail.html?id={data['track'].pk}",
        "/subject-language.html": f"/subject-language.html?subjectId={data['subject'].pk}&track={data['track'].pk}",
        "/subject-materials.html": f"/subject-materials.html?subjectId={data['subject'].pk}&track={data['track'].pk}",
    }
