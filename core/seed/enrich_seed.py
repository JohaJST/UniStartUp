# -*- coding: utf-8 -*-
"""Дополняет core/seed/unigo-notion-by-models.json (в БД ничего не грузит):
описания вузов, общий bg_img программ, DirectionJob, убирает statistics/achievements,
добавляет QuestionTopic / EntranceExam / SampleTest / SampleQuestion / SampleAnswer / Analiz_Steps
из static/data/sample-exam.json. Запуск: python3 core/seed/enrich_seed.py"""
import json, re, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from _university_descriptions import D as UDESC, BASIS

seed = json.loads((HERE / "unigo-notion-by-models.json").read_text(encoding="utf-8"))
L = ("uz", "ru", "en")

# 1. University.desc
for r in seed["University"]:
    for l in L:
        r["fields"]["desc_" + l] = UDESC[r["ref"]][l]
    r["_desc_basis"] = BASIS[r["ref"]]

# 2. UniversityTrack: общий временный bg_img, без statistics/achievements
BG = "tracks/backgrounds/default-track-bg.jpg"
for t in seed["UniversityTrack"]:
    f = t["fields"]
    ach = {l: f.pop("achievements_" + l, None) for l in L}
    for l in L:
        f.pop("statistics_" + l, None)
    if ach["uz"]:  # QMU-диплом переносим в desc, поля в модели нет
        for l in L:
            if ach[l] and ach[l] not in (f["desc_" + l] or ""):
                f["desc_" + l] = ((f["desc_" + l] or "").rstrip() + " " + ach[l]).strip()
    f["bg_img"] = BG
seed["_readme"]["bg_img_temporary"] = ("Всем программам временно один файл: загрузчик копирует static/images/turin_bg.jpg "
    "в media/" + BG + ". Потом заменить фонами программ/вузов.")

# 3. Direction.jobs -> DirectionJob
jobs = []
for r in seed["Direction"]:
    f = r["fields"]
    if f.get("jobs_uz"):
        parts = {l: [x.strip() for x in re.split(r",\s*", f["jobs_" + l])] for l in L}
        assert len({len(v) for v in parts.values()}) == 1, r["ref"]
        for i in range(len(parts["uz"])):
            jobs.append({"ref": "%s#%d" % (r["ref"], i + 1),
                         "fields": {"direction": r["ref"], "order": i,
                                    **{"name_" + l: parts[l][i] for l in L}}})
    for l in L:
        f.pop("jobs_" + l, None)
    r["_frontend_hint"] = r.pop("frontend_hint", None)
seed["DirectionJob"] = jobs

# 4. Пробный экзамен из static/data/sample-exam.json
ex = json.loads((ROOT / "static/data/sample-exam.json").read_text(encoding="utf-8"))
def tr(v, key):
    if v is None: return {key + "_" + l: None for l in L}
    if isinstance(v, str): v = {l: v for l in L}
    return {key + "_" + l: v.get(l) or v.get("uz") or v.get("en") for l in L}
topics = [{"ref": k, "fields": {**tr(v["name"], "name"), "icon": v["icon"]}} for k, v in ex["topics"].items()]
turin_tracks = [t["ref"] for t in seed["UniversityTrack"] if t["fields"]["university"] == "TURIN"]
exam = {"ref": "TIL", "fields": {
    **tr({"uz": "TIL (Test in Laib)", "ru": "TIL (Test in Laib)", "en": "TIL (Test in Laib)"}, "name"),
    **tr({"uz": "TIL yo'nalishi bo'yicha kirish imtihoni formati, fanlar kesimida savollar soni va baholash tizimi bilan tanishib chiqing.",
          "ru": "Ознакомьтесь с форматом вступительного онлайн-теста TIL (Politecnico di Torino), разбивкой вопросов по предметам и системой штрафов.",
          "en": "Explore the official TIL (Test in Laib) entrance exam format, subject weights, and penalty scoring rules."}, "desc"),
    "correct_points": ex["config"]["points_correct"], "penalty_points": ex["config"]["points_wrong"], "skip_points": 0,
    "duration_minutes": ex["config"]["duration_minutes"], "total_questions": ex["config"]["total_questions"]},
    "university_tracks": turin_tracks,
    "_note": "В текущей модели EntranceExam.university_track — один FK, поэтому для 12 программ TTPU пришлось бы создавать 12 копий экзамена. "
             "Список university_tracks — предложение для схемы M2M (см. docs/SEED-DECISIONS.md, В7); привязка TIL ко всем TTPU-программам — предположение."}
test = {"ref": "SAMPLE_TRY", "fields": {"entrance_exam": "TIL",
    **tr("Sample Try", "title"),
    **tr({"uz": "Imtihon formatini amaliy ravishda sinab ko'ring (savollar darajasi real imtihonga yaqinlashtirilgan).",
          "ru": "Проверьте свои силы на практике (сложность вопросов соответствует реальному экзамену TIL).",
          "en": "Practice with authentic TIL-level sample questions before the real exam."}, "desc")}}
questions, answers, steps = [], [], []
for q in ex["questions"]:
    qref = "Q%d" % q["id"]
    questions.append({"ref": qref, "fields": {"sample_test": "SAMPLE_TRY", "topic": q["topic"], **tr(q["text"], "text"),
        "img": ("tests/questions/" + pathlib.Path(q["image"]).name) if q["image"] else None},
        "_img_source": q["image"]})
    for i, o in enumerate(q["options"]):
        why = q["why"][i]
        answers.append({"ref": "%s-%s" % (qref, "ABCDE"[i]), "fields": {"sample_question": qref, "order": i,
            **tr(o, "text"), "is_correct": i == q["correct"], "analiz_uz": None, "analiz_ru": None, "analiz_en": None,
            **tr(why, "why"), "img": None}})
    for n, s in enumerate(q["steps"], 1):
        steps.append({"ref": "%s-S%d" % (qref, n), "fields": {"question": qref, "step_num": n, **tr(s["text"], "text"),
            "math": s.get("math"), "img": None}})
seed["QuestionTopic"], seed["EntranceExam"], seed["SampleTest"] = topics, [exam], [test]
seed["SampleQuestion"], seed["SampleAnswer"], seed["Analiz_Steps"] = questions, answers, steps

seed["_readme"]["load_order"] = ["Direction", "DirectionJob", "University", "Faculty", "UniversityTrack",
    "QuestionTopic", "EntranceExam", "SampleTest", "SampleQuestion", "SampleAnswer", "Analiz_Steps"]
seed["_readme"]["not_included"] = "Subject, TrackSubject, TopicMaterial, Instruction, ExamSubjectRule (нужны Subject) — по решению Amina пока не трогаем."
seed["_readme"]["sample_exam_source"] = "static/data/sample-exam.json: 6 уникальных вопросов; config.total_questions=40 — фронт повторяет пул до 40."
(HERE / "unigo-notion-by-models.json").write_text(json.dumps(seed, ensure_ascii=False, indent=1), encoding="utf-8")
print({k: len(v) for k, v in seed.items() if isinstance(v, list)})
