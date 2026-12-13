import json

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from django.db.models import Count

from core import ui
from core.models import Direction, Lead, University

PAGES_DIR = "qabul_uz_full_multipage_site"


def _page(template_name):
    def view(request):
        return render(request, f"{PAGES_DIR}/{template_name}")
    return view


direction_detail = _page("direction-detail.html")
university_detail = _page("university-detail.html")
track_detail = _page("track-detail.html")
subject_language = _page("subject-language.html")
subject_materials = _page("subject-materials.html")
exam_instructions = _page("exam-instructions.html")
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
