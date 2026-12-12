import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from core.models import Lead

PAGES_DIR = "qabul_uz_full_multipage_site"


def _page(template_name):
    def view(request):
        return render(request, f"{PAGES_DIR}/{template_name}")
    return view


home = _page("index.html")
directions = _page("directions.html")
direction_detail = _page("direction-detail.html")
universities = _page("universities.html")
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
