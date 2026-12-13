import json

from django.conf import settings
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from django.db.models import Count

from core import ui
from core.models import Direction, EntranceExam, Lead, University, UniversityTrack

PAGES_DIR = "qabul_uz_full_multipage_site"


def _page(template_name):
    def view(request):
        return render(request, f"{PAGES_DIR}/{template_name}")
    return view


subject_language = _page("subject-language.html")
subject_materials = _page("subject-materials.html")
exam_format = _page("exam-format.html")
result = _page("result.html")
prep_course = _page("prep-landing.html")

@require_POST
def lead_create(request):
    """Сохраняет заявку с формы курса. Тело: JSON {name, phone}."""
    try:
        data = json.loads(request.body or b"{}")
    except ValueError:
        return JsonResponse({"ok": False}, status=400)
    name = str(data.get("name", "")).strip()[:255]
    phone = str(data.get("phone", "")).strip()[:50]
    if not name or not phone:
        return JsonResponse({"ok": False}, status=400)
    track = str(data.get("track", "")).strip()[:50] or None
    Lead.objects.create(name=name, phone=phone, track=track)
    return JsonResponse({"ok": True}, status=201)


def _all_langs(obj, field):
    """Значения поля на всех языках одной строкой в нижнем регистре: поиск работает на любом языке."""
    values = []
    for code, _ in settings.LANGUAGES:
        value = getattr(obj, f"{field}_{code}", None)
        if value:
            values.append(value)
    return " ".join(values).lower()


def home(request):
    return render(request, f"{PAGES_DIR}/index.html", {
        "directions_total": Direction.objects.count(),
        "universities_total": University.objects.count(),
    })


def directions(request):
    items = (
        Direction.objects
        .annotate(
            uni_count=Count("tracks__university", distinct=True),
            program_count=Count("tracks", distinct=True),
        )
        .order_by("pk")
    )
    rows = [
        {
            "id": d.pk,
            "name": d.name,
            "short_desc": d.short_desc,
            "category": d.category,
            "icon": d.icon,
            "color": ui.icon_color(d.icon),
            "uni_count": d.uni_count,
            "search": _all_langs(d, "name"),
        }
        for d in items
    ]
    return render(request, f"{PAGES_DIR}/directions.html", {"directions": rows})


def universities(request):
    items = (
        University.objects
        .annotate(
            faculties_count=Count("faculties", distinct=True),
            directions_count=Count("tracks__direction", distinct=True),
        )
        .order_by("pk")
    )
    rows = [
        {
            "id": u.pk,
            "name": u.name,
            "country": u.country,
            "desc": u.desc,
            "website_url": ui.safe_url(u.website_url),
            "mark": ui.uni_mark(u),
            "faculties_count": u.faculties_count,
            "directions_count": u.directions_count,
            "search": f"{u.name} {u.short_name or ''} {_all_langs(u, 'country')}".lower(),
        }
        for u in items
    ]
    return render(request, f"{PAGES_DIR}/universities.html", {"universities": rows})


def _pk(request, name="id"):
    """?id=N: только положительное целое, иначе 404 (никаких запасных страниц «по умолчанию»)."""
    raw = request.GET.get(name, "")
    if not raw.isascii() or not raw.isdigit() or not (0 < int(raw) < 2**31):
        raise Http404("Некорректный идентификатор")
    return int(raw)


def _track_rows(tracks):
    """Карточки программ для страниц направления и вуза (запросы к БД не дублируются)."""
    rows = []
    for t in tracks:
        u = t.university
        rows.append({
            "id": t.pk,
            "name": t.track_name,
            "desc": t.desc,
            "foundation": t.foundation_years or 0,
            "bachelor": t.bachelor_years,
            "exam": ui.exam_label(t),
            "uni": u,
            "mark": ui.uni_mark(u),
            "search": f"{_all_langs(t, 'track_name')} {t.desc or ''} {u.name} {u.short_name or ''}".lower(),
        })
    return rows


def _tracks_qs(**filters):
    return (
        UniversityTrack.objects.filter(**filters)
        .select_related("university", "direction")
        .prefetch_related("entrance_exams__subject_rules__subject")
        .order_by("university_id", "pk")
    )


def direction_detail(request):
    d = get_object_or_404(Direction.objects.prefetch_related("jobs"), pk=_pk(request))
    rows = _track_rows(_tracks_qs(direction=d))
    chips = {}
    for r in rows:
        chip = chips.setdefault(r["uni"].pk, {"id": r["uni"].pk, "short": r["mark"]["text"], "count": 0})
        chip["count"] += 1
    return render(request, f"{PAGES_DIR}/direction-detail.html", {
        "d": d,
        "jobs": [j.name for j in d.jobs.all()],
        "hero_style": ui.direction_hero_style(d),
        "programs": rows,
        "chips": list(chips.values()),
        "uni_total": len(chips),
        "prog_total": len(rows),
        "color": ui.icon_color(d.icon),
    })


def university_detail(request):
    u = get_object_or_404(University, pk=_pk(request))
    tracks = list(_tracks_qs(university=u))
    rows = _track_rows(tracks)
    for r, t in zip(rows, tracks):
        r["direction_name"] = t.direction.name
    return render(request, f"{PAGES_DIR}/university-detail.html", {
        "u": u,
        "mark": ui.uni_mark(u),
        "hero_style": ui.university_hero_style(u),
        "tel": ui.tel_href(u.phone),
        "site": ui.safe_url(u.website_url),
        "site_label": ui.site_label(ui.safe_url(u.website_url)),
        "programs": rows,
        "prog_total": len(rows),
    })


def track_detail(request):
    t = get_object_or_404(
        UniversityTrack.objects.select_related("university", "direction", "faculty")
        .prefetch_related("track_subjects__subject"),
        pk=_pk(request),
    )
    u = t.university
    foundation = t.foundation_years or 0
    return render(request, f"{PAGES_DIR}/track-detail.html", {
        "t": t,
        "u": u,
        "mark": ui.uni_mark(u),
        "hero_style": ui.hero_style(t.bg_img.url if t.bg_img else (u.bg.url if u.bg else "")),
        "tel": ui.tel_href(u.phone),
        "site": ui.safe_url(u.website_url),
        "site_label": ui.site_label(ui.safe_url(u.website_url)),
        "foundation": foundation,
        "bachelor": t.bachelor_years,
        "total_years": foundation + t.bachelor_years,
        "about": t.desc or u.desc,
        "subjects": [
            {"ts": ts, "name": ts.subject.name, "icon": ts.subject.icon, "color": ui.subject_color(i)}
            for i, ts in enumerate(t.track_subjects.all())
        ],
    })


def exam_instructions(request):
    """
    Инструкция к пробному экзамену. Параметры (вопросы, минуты, баллы) берутся из EntranceExam:
    экзамен выбранной программы (?track=N) или, без программы, первый экзамен с пробным тестом.
    """
    track = None
    if "track" in request.GET:
        track = get_object_or_404(
            UniversityTrack.objects.select_related("university"), pk=_pk(request, "track")
        )
    exams = EntranceExam.objects.all()
    exam = None
    if track:
        exam = exams.filter(university_tracks=track).first()
    if exam is None:
        exam = exams.filter(sample_tests__isnull=False).order_by("pk").first() or exams.order_by("pk").first()
    return render(request, f"{PAGES_DIR}/exam-instructions.html", {"exam": exam, "track": track})
