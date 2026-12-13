"""Минимальные данные для тестов страниц, которые требуют записи в БД (?id=N)."""

from core.models import Direction, University, UniversityTrack


def make_site_data():
    """Направление, вуз и программа. Возвращает словарь с объектами."""
    d = Direction.objects.create(name="Dir", category="aniq", icon="it")
    u = University.objects.create(name="Uni", short_name="UNI", location="City", phone="+998 71 111 22 33",
                                  website_url="https://uni.example")
    t = UniversityTrack.objects.create(university=u, direction=d, track_name="Track", bachelor_years=4,
                                       bg_img="tracks/backgrounds/x.jpg")
    return {"direction": d, "university": u, "track": t}


def page_urls(data):
    return {
        "/direction-detail.html": f"/direction-detail.html?id={data['direction'].pk}",
        "/university-detail.html": f"/university-detail.html?id={data['university'].pk}",
        "/track-detail.html": f"/track-detail.html?id={data['track'].pk}",
    }
