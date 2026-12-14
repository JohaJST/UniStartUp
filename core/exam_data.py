"""Пробный экзамен из БД в том же JSON-формате, что был в core/seed/sample-exam.json.

Фронт (static/js/sample-exam.js) не менялся: он получает те же ключи config/topics/questions.
Тексты отдаются сразу на трёх языках {uz, ru, en}; пустой перевод заменяется на uz/en.
"""

from django.conf import settings

from core.models import SampleTest

LANGS = [code for code, _ in settings.LANGUAGES]


def tr(obj, field):
    """Значение поля на всех языках: {uz, ru, en}; пустой язык берёт uz, затем en."""
    vals = {code: (getattr(obj, f"{field}_{code}", None) or "") for code in LANGS}
    base = vals.get("uz") or vals.get("en") or next((v for v in vals.values() if v), "")
    return {code: (v or base) for code, v in vals.items()}


def _media(f):
    return f.url if f else None


def sample_test_for(exam):
    return SampleTest.objects.filter(entrance_exam=exam).order_by("pk").first()


def questions_count(test):
    """Сколько вопросов реально в пробном тесте (число на инструкции = экран экзамена = результат)."""
    return test.questions.count() if test else None


def build_sample(exam, test):
    questions_qs = (
        test.questions.select_related("topic")
        .prefetch_related("answers", "steps")
        .order_by("order", "pk")
    )
    topics, questions = {}, []
    for q in questions_qs:
        key = f"t{q.topic_id}" if q.topic_id else "others"
        if key not in topics:
            if q.topic_id:
                topics[key] = {"icon": q.topic.icon or "", "name": tr(q.topic, "name")}
            else:
                topics[key] = {"icon": "+", "name": {c: "—" for c in LANGS}}
        answers = sorted(q.answers.all(), key=lambda a: (a.order, a.pk))
        correct = next((i for i, a in enumerate(answers) if a.is_correct), None)
        steps = []
        for s in sorted(q.steps.all(), key=lambda s: (s.step_num, s.pk)):
            step = {"text": tr(s, "text")}
            if s.math:
                step["math"] = s.math
            if s.img:
                step["image"] = _media(s.img)
            steps.append(step)
        questions.append({
            "id": q.pk,
            "topic": key,
            "image": _media(q.img),
            "text": tr(q, "text"),
            "options": [tr(a, "text") for a in answers],
            "correct": correct,
            "steps": steps,
            "why": [None if a.is_correct or not any(tr(a, "why").values()) else tr(a, "why") for a in answers],
        })
    return {
        "config": {
            "total_questions": len(questions),  # ровно столько, сколько есть в БД: без повторов и «накрутки»
            "duration_minutes": exam.minutes,
            "points_correct": float(exam.correct_points),
            "points_wrong": float(exam.penalty_points),
            "points_skip": float(exam.skip_points),
        },
        "exam": {"name": tr(exam, "name"), "desc": tr(exam, "desc")},
        "test": {"title": tr(test, "title"), "desc": tr(test, "desc")},
        "subjects": [
            {"name": tr(r.subject, "name"), "count": r.questions_count}
            for r in exam.subject_rules.select_related("subject").order_by("pk")
        ],
        "topics": topics,
        "questions": questions,
    }
