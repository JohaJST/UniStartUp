import json
import logging
from datetime import datetime, timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from django.db.models import Count

from core import exam_data, leads, seo, ui
from core.search import langs_text, normalize
from src.throttle import client_ip, hit

from core.models import Direction, EntranceExam, Lead, Subject, TopicMaterial, TrackSubject, University, UniversityTrack

PAGES_DIR = "qabul_uz_full_multipage_site"


def _page(template_name):
    def view(request):
        return render(request, f"{PAGES_DIR}/{template_name}")
    return view



LEAD_MAX_BODY = 4096
logger = logging.getLogger("core.leads")


def _lead_response(ok, status, error=None):
    payload = {"ok": ok}
    if error:
        payload["error"] = error
    return JsonResponse(payload, status=status)


def _notify_new_lead(lead):
    """Письмо менеджерам (если задан DJANGO_LEAD_NOTIFY_EMAILS). Ошибка почты заявку не ломает."""
    recipients = getattr(settings, "LEAD_NOTIFY_EMAILS", [])
    if not recipients:
        return
    try:
        send_mail(
            "Новая заявка на курс UniGo Prep",
            f"Имя: {lead.name}\nТелефон: {lead.phone}\nТрек: {lead.track or '-'}\n",
            None,
            recipients,
            fail_silently=False,
        )
    except Exception:  # noqa: BLE001 — почта не должна ронять приём заявки
        logger.warning("lead notify failed id=%s", lead.pk)


@require_POST
def lead_create(request):
    """
    Заявка с формы курса. Тело: JSON {name, phone, track?, website, token}.

    Защита: только application/json и малое тело, проверка и нормализация полей, ловушка-honeypot
    (`website`), подписанный токен формы со временем заполнения, ограничение частоты по IP
    и по телефону, защита от дублей. Ботов не выдаём: на ловушку отвечаем «успехом» без записи.
    """
    if request.content_type != "application/json":
        return _lead_response(False, 415, "content_type")
    try:
        length = int(request.META.get("CONTENT_LENGTH") or 0)
    except ValueError:
        return _lead_response(False, 400, "length")
    if length <= 0 or length > LEAD_MAX_BODY:
        return _lead_response(False, 413 if length > LEAD_MAX_BODY else 400, "length")
    try:
        data = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return _lead_response(False, 400, "json")
    if not isinstance(data, dict):
        return _lead_response(False, 400, "json")

    ip = client_ip(request)
    # Общий ограничитель до любой работы: 5 попыток за 10 минут и 30 за сутки с одного IP.
    if not (hit("lead-ip-short", ip, 5, 600) and hit("lead-ip-day", ip, 30, 86400)):
        logger.warning("lead rejected reason=rate_ip")
        response = _lead_response(False, 429, "rate")
        response["Retry-After"] = "600"
        return response
    if not hit("lead-global", "all", 300, 3600):
        logger.warning("lead rejected reason=rate_global")
        response = _lead_response(False, 429, "rate")
        response["Retry-After"] = "600"
        return response

    # Ловушка для ботов: человек это поле не видит и не заполняет.
    if data.get("website"):
        logger.info("lead dropped reason=honeypot")
        return _lead_response(True, 201)
    state = leads.check_token(data.get("token"))
    if state == "bad":
        return _lead_response(False, 400, "token")
    if state == "fast":
        logger.info("lead dropped reason=too_fast")
        return _lead_response(True, 201)

    try:
        name = leads.clean_name(data.get("name"))
        phone = leads.clean_phone(data.get("phone"))
    except leads.LeadError as exc:
        return _lead_response(False, 400, exc.code)
    track = leads.clean_track(data.get("track"))

    # Один телефон — не больше 3 заявок в сутки, а повтор в течение суток считаем уже принятым.
    if not hit("lead-phone", phone, 3, 86400):
        logger.warning("lead rejected reason=rate_phone")
        return _lead_response(True, 201)
    since = datetime.now() - timedelta(days=1)
    if Lead.objects.filter(phone=phone, created_at__gte=since).exists():
        logger.info("lead dropped reason=duplicate")
        return _lead_response(True, 201)

    lead = Lead.objects.create(name=name, phone=phone, track=track)
    logger.info("lead created id=%s", lead.pk)
    _notify_new_lead(lead)
    return _lead_response(True, 201)


# Карточки лендинга prep-курса: (University.short_name, трек в заявке, полное название, цвет, ключ описания, логотип)
PREP_UNIS = (
    ("WIUT", "Westminster", "Westminster International University in Tashkent (WIUT)", "blue", "lp2_u_about_w",
     "images/universities/logos/wiut.png"),
    ("INHA", "INHA", "Inha University in Tashkent", "violet", "lp2_u_about_i", "images/universities/logos/inha.jpg"),
    ("TTPU", "Turin", "Turin Polytechnic University in Tashkent (TTPU)", "teal", "lp2_u_about_t",
     "images/universities/logos/ttpu.webp"),
)


def _prep_unis():
    """Три вуза prep-курса с реальными программами и вступительным экзаменом из БД (если они там есть)."""
    found = {
        (u.short_name or "").upper(): u
        for u in University.objects.filter(short_name__in=[c for c, *_ in PREP_UNIS])
        .prefetch_related("tracks")
    }
    cards = []
    for code, track, full_name, color, about_key, logo in PREP_UNIS:
        u = found.get(code)
        programs = [t.track_name for t in sorted(u.tracks.all(), key=lambda t: t.pk)] if u else []
        exam = (
            EntranceExam.objects.filter(university_tracks__university=u).distinct().order_by("pk").first()
            if u else None
        )
        cards.append({
            "code": code, "track": track, "full_name": full_name, "color": color, "about_key": about_key, "logo": logo,
            "uni": u, "programs": programs,
            "exam": exam,
        })
    return cards


def prep_course(request):
    exam = _pick_exam(None)
    test = exam_data.sample_test_for(exam) if exam else None
    return render(request, f"{PAGES_DIR}/prep-landing.html", {
        "lead_token": leads.make_token(),
        "unis": _prep_unis(),
        # Макет в блоке «Что внутри кабинета» берёт те же вопросы, что и настоящий sample test
        "demo_url": reverse("exam_sample", args=[exam.pk]) if test else "",
        "demo_count": exam_data.questions_count(test) if test else None,
        "demo_minutes": exam.minutes if test else None,
        "seo": seo.page(request, title_key="lp_title", desc_key="seo_prep_desc"),
    })


JOBS_SHOWN = 3


def _search_blob(*parts):
    """Строка для клиентского поиска: уже нормализована (регистр, ё/е, апострофы), см. core/search.py."""
    return " ".join(p for p in parts if p)


def _jobs_search(direction):
    """Профессии направления на всех языках: поиск по списку находит и профессию."""
    return " ".join(langs_text(j, "name") for j in direction.jobs.all())


def home(request):
    return render(request, f"{PAGES_DIR}/index.html", {
        "directions_total": Direction.objects.count(),
        "universities_total": University.objects.count(),
        "seo": seo.page(request, title_key="title_home", desc_key="seo_home_desc"),
    })


def directions(request):
    items = (
        Direction.objects
        .annotate(
            uni_count=Count("tracks__university", distinct=True),
            program_count=Count("tracks", distinct=True),
        )
        .prefetch_related("jobs")
        .order_by("pk")
    )
    rows = []
    for d in items:
        jobs = [j.name for j in d.jobs.all()]
        rows.append({
            "id": d.pk,
            "name": d.name,
            "short_desc": d.short_desc,
            "category": d.category,
            "icon": d.icon,
            "color": ui.icon_color(d.icon),
            "uni_count": d.uni_count,
            # Профессии: на карточке видны первые JOBS_SHOWN, остальные идут в «+N» (подсказка со всем списком)
            "jobs": jobs[:JOBS_SHOWN],
            "jobs_more": jobs[JOBS_SHOWN:],
            "search": _search_blob(langs_text(d, "name", "short_desc"), _jobs_search(d)),
        })
    return render(request, f"{PAGES_DIR}/directions.html", {
        "directions": rows,
        "seo": seo.page(request, title_key="title_directions", desc_key="seo_directions_desc"),
    })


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
            "search": _search_blob(langs_text(u, "name", "country", "location"), normalize(u.short_name)),
        }
        for u in items
    ]
    return render(request, f"{PAGES_DIR}/universities.html", {
        "universities": rows,
        "seo": seo.page(request, title_key="title_universities", desc_key="seo_universities_desc"),
    })


def _pk(request, name="id"):
    """?id=N: только положительное целое, иначе 404 (никаких запасных страниц «по умолчанию»)."""
    raw = request.GET.get(name, "")
    if not raw.isascii() or not raw.isdigit() or not (0 < int(raw) < 2**31):
        raise Http404("Некорректный идентификатор")
    return int(raw)


def _optional_track(request):
    """?track=N (необязателен): программа, через которую пользователь пришёл. Если задан, но неверный — 404."""
    if "track" not in request.GET:
        return None
    return get_object_or_404(UniversityTrack.objects.select_related("university"), pk=_pk(request, "track"))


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
            "search": _search_blob(
                langs_text(t, "track_name"),
                langs_text(u, "name"),
                normalize(u.short_name),
                langs_text(t.direction, "name"),
                langs_text(t.faculty, "name") if t.faculty_id else "",
            ),
        })
    return rows


def _tracks_qs(**filters):
    return (
        UniversityTrack.objects.filter(**filters)
        .select_related("university", "direction", "faculty")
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
        "seo": seo.page(
            request, title=f"{settings.APP_NAME} — {d.name}", description=d.desc or d.short_desc,
            desc_key="seo_direction_desc", desc_args={"name": d.name}, image=seo.image_url(d.bg_img, d.logo),
            params={"id": d.pk},
        ),
    })


def university_detail(request):
    u = get_object_or_404(University, pk=_pk(request))
    tracks = list(_tracks_qs(university=u))
    rows = _track_rows(tracks)
    for r, t in zip(rows, tracks):
        r["direction_name"] = t.direction.name
        r["faculty_name"] = t.faculty.name if t.faculty_id else ""
    return render(request, f"{PAGES_DIR}/university-detail.html", {
        "u": u,
        "mark": ui.uni_mark(u),
        "hero_style": ui.university_hero_style(u),
        "tel": ui.tel_href(u.phone),
        "site": ui.safe_url(u.website_url),
        "site_label": ui.site_label(ui.safe_url(u.website_url)),
        "programs": rows,
        "prog_total": len(rows),
        "seo": seo.page(
            request, title=f"{settings.APP_NAME} — {u.name}", description=u.desc,
            desc_key="seo_university_desc", desc_args={"name": u.name, "location": u.location},
            image=seo.image_url(u.bg, u.logo), params={"id": u.pk},
        ),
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
        "seo": seo.page(
            request, title=f"{settings.APP_NAME} — {u.name} · {t.track_name}", description=t.desc or u.desc,
            desc_key="seo_track_desc", desc_args={"track": t.track_name, "uni": u.name},
            image=seo.image_url(t.bg_img, u.bg, u.logo), params={"id": t.pk},
        ),
    })


def _pick_exam(track):
    """Экзамен для страниц экзамена: одна логика для инструкции, экрана вопросов и результата.

    Сначала экзамен программы (?track=N) с пробным тестом, затем первый экзамен с пробным тестом;
    если пробных тестов нет вовсе — экзамен программы или любой экзамен (или None).
    """
    exams = EntranceExam.objects.prefetch_related("subject_rules__subject")
    with_test = exams.filter(sample_tests__isnull=False).distinct()
    exam = with_test.filter(university_tracks=track).first() if track else None
    exam = exam or with_test.order_by("pk").first()
    if exam is None and track:
        exam = exams.filter(university_tracks=track).first()
    return exam or exams.order_by("pk").first()


def exam_instructions(request):
    """
    Инструкция к пробному экзамену. Всё берётся из БД: EntranceExam (название, описание, минуты, число вопросов,
    баллы), ExamSubjectRule (предметы и число вопросов), SampleTest (название и описание пробного теста).
    """
    track = _optional_track(request)
    exam = _pick_exam(track)
    test = exam_data.sample_test_for(exam) if exam else None
    rules = list(exam.subject_rules.all()) if exam else []
    # Число вопросов: реальное количество в пробном тесте (экран экзамена показывает столько же);
    # нет пробного теста — запасное EntranceExam.questions_total.
    count = exam_data.questions_count(test) if test else (exam.questions_total if exam else None)
    return render(request, f"{PAGES_DIR}/exam-instructions.html", {
        "exam": exam, "track": track, "test": test, "questions_count": count,
        "rules": rules, "rules_total": sum(r.questions_count for r in rules),
        "seo": seo.page(request, title_key="title_exam_intro", desc_key="seo_exam_desc", noindex=True),
    })


def _sample_exam_for(request):
    """Экзамен с пробным тестом (та же логика, что у инструкции). Нет ни одного — 404."""
    track = _optional_track(request)
    exam = _pick_exam(track)
    if exam is None or exam_data.sample_test_for(exam) is None:
        raise Http404("Нет пробного экзамена")
    return exam, track


def _sample_page(template_name, title_key):
    def view(request):
        exam, track = _sample_exam_for(request)
        return render(request, f"{PAGES_DIR}/{template_name}", {
            "exam": exam, "track": track, "sample_url": reverse("exam_sample", args=[exam.pk]),
            "seo": seo.page(request, title_key=title_key, desc_key="seo_exam_desc", noindex=True),
        })
    return view


exam_format = _sample_page("exam-format.html", "title_exam")
result = _sample_page("result.html", "title_result")


@require_GET
def exam_sample(request, pk):
    """JSON пробного экзамена (вопросы, варианты, решения, переводы). Только чтение, без персональных данных."""
    exam = get_object_or_404(EntranceExam, pk=pk)
    test = exam_data.sample_test_for(exam)
    if test is None:
        raise Http404("Нет пробного теста")
    resp = JsonResponse(exam_data.build_sample(exam, test), json_dumps_params={"ensure_ascii": False})
    resp["Cache-Control"] = "public, max-age=300"
    return resp


MATERIAL_LANG_COOKIE = "qb_matlang"


def _material_lang(request):
    """Язык учебных материалов: cookie выбора на странице языка, иначе язык интерфейса."""
    chosen = request.COOKIES.get(MATERIAL_LANG_COOKIE)
    codes = [c for c, _ in settings.LANGUAGES]
    return chosen if chosen in codes else (getattr(request, "LANGUAGE_CODE", None) or settings.LANGUAGE_CODE)


def _subject_query(request):
    """?subjectId=N и необязательный ?track=N -> (предмет, программа или None)."""
    return get_object_or_404(Subject, pk=_pk(request, "subjectId")), _optional_track(request)


def _chain_qs(subject, track):
    qs = f"?subjectId={subject.pk}"
    return qs + (f"&track={track.pk}" if track else "")


def subject_language(request):
    subject, track = _subject_query(request)
    return render(request, f"{PAGES_DIR}/subject-language.html", {
        "subject": subject,
        "track": track,
        "tag_args": json.dumps({"subject": subject.name}, ensure_ascii=False),
        "next_url": reverse("subject_materials") + _chain_qs(subject, track),
        "initial_lang": _material_lang(request),
        "seo": seo.page(request, title_key="title_lang", desc_key="seo_materials_desc",
                        desc_args={"subject": subject.name}, noindex=True),
    })


def subject_materials(request):
    subject, track = _subject_query(request)
    langs = list(TopicMaterial.objects.filter(subject=subject).prefetch_related("instructions"))
    wanted = _material_lang(request)
    ui_lang = getattr(request, "LANGUAGE_CODE", settings.LANGUAGE_CODE)
    by_lang = {m.language: m for m in langs}
    material = by_lang.get(wanted) or by_lang.get(ui_lang) or (langs[0] if langs else None)
    track_subject = (
        TrackSubject.objects.filter(university_track=track, subject=subject).first() if track else None
    )
    pdf_url, pdf_size = "", ""
    video = ""
    if material:
        video = ui.safe_url(material.youtube_url)
        if material.book_pdf:
            pdf_url = material.book_pdf.url
            try:
                pdf_size = f"{material.book_pdf.size / 1048576:.1f} MB"
            except OSError:
                pdf_size = ""
        else:
            pdf_url = ui.safe_url(material.book_url)
    return render(request, f"{PAGES_DIR}/subject-materials.html", {
        "subject": subject,
        "track": track,
        "ts": track_subject,
        "material": material,
        "video_url": video,
        "pdf_url": pdf_url,
        "pdf_size": pdf_size,
        "steps": list(material.instructions.all()) if material else [],
        "lang_url": reverse("subject_language") + _chain_qs(subject, track),
        # Без материалов страница пустая — в поиск не берём
        "seo": seo.page(
            request, title=f"{settings.APP_NAME} — {subject.name}", desc_key="seo_materials_desc",
            desc_args={"subject": subject.name}, noindex=material is None, params={"subjectId": subject.pk},
        ),
    })


@require_GET
def sitemap_xml(request):
    resp = HttpResponse(seo.sitemap_xml(request), content_type="application/xml; charset=utf-8")
    resp["Cache-Control"] = "public, max-age=3600"
    return resp


@require_GET
def robots_txt(request):
    resp = HttpResponse(seo.robots_txt(request), content_type="text/plain; charset=utf-8")
    resp["Cache-Control"] = "public, max-age=3600"
    return resp
