# -*- coding: utf-8 -*-
"""Решения Amina от 2026-12-12 поверх core/seed/unigo-notion-by-models.json (идемпотентно, в БД не грузит):
NUU -> NEWUU (NewUU), склейка UK-факультетов INHA, категории/иконки направлений, Subject, логотипы вузов."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
P = HERE / "unigo-notion-by-models.json"
seed = json.loads(P.read_text(encoding="utf-8"))
L = ("uz", "ru", "en")

# 1. NUU -> NEWUU (опечатка: это NewUU, New Uzbekistan University)
raw = json.dumps(seed, ensure_ascii=False)
raw = raw.replace('"NUU"', '"NEWUU"').replace('"NUU::', '"NEWUU::')
seed = json.loads(raw)
for r in seed["University"]:
    if r["ref"] == "NEWUU":
        r["fields"]["short_name"] = "NewUU"
        for l in L:
            r["fields"]["name_" + l] = "New Uzbekistan University"

# 2. INHA: один факультет «UK Program» (31 факультет)
old_it, old_bm, new = "INHA::UK Program — Information Technology", "INHA::UK Program — Business Management", "INHA::UK Program"
if any(f["ref"] == old_it for f in seed["Faculty"]):
    desc = {"uz": "Britaniya dasturi. Information Technology bo'yicha keyinchalik 3 ta mutaxassislikdan birini tanlash mumkin (Artificial Intelligence, Cyber Security, Data Engineering); Business Management alohida dastur.",
            "ru": "Британская программа. По Information Technology позже можно выбрать одну из 3 специализаций (Artificial Intelligence, Cyber Security, Data Engineering); Business Management — отдельная программа.",
            "en": "UK programme. In Information Technology students can later choose one of 3 majors (Artificial Intelligence, Cyber Security, Data Engineering); Business Management is a separate programme."}
    out, done = [], False
    for f in seed["Faculty"]:
        if f["ref"] in (old_it, old_bm):
            if not done:
                f["ref"] = new
                for l in L:
                    f["fields"]["name_" + l] = "UK Program"; f["fields"]["desc_" + l] = desc[l]
                out.append(f); done = True
            continue
        out.append(f)
    seed["Faculty"] = out
    for t in seed["UniversityTrack"]:
        if t["fields"]["faculty"] in (old_it, old_bm):
            t["fields"]["faculty"] = new
            t["ref"] = t["ref"].replace("UK Program — Information Technology", "UK Program").replace("UK Program — Business Management", "UK Program")
    # order внутри вуза: 0,1,2,3
    cnt = {}
    for f in seed["Faculty"]:
        u = f["fields"]["university"]; f["fields"]["order"] = cnt.get(u, 0); cnt[u] = cnt.get(u, 0) + 1

# 3. Direction: category / icon (по docs/NOTION-SEED-CHECK.md 2.3 + категория tibbiyot)
CI = {1: ("aniq", "it"), 2: ("aniq", "it"), 3: ("aniq", "it"), 4: ("aniq", "it"), 5: ("gumanitar", "business"), 6: ("gumanitar", "business"),
      7: ("gumanitar", "finance"), 8: ("gumanitar", "finance"), 9: ("gumanitar", "business"), 10: ("gumanitar", "business"),
      11: ("texnik", "engineering"), 12: ("texnik", "engineering"), 13: ("texnik", "engineering"), 14: ("texnik", "engineering"),
      15: ("sanat", "architecture"), 16: ("tibbiyot", "medicine"), 17: ("tibbiyot", "medicine"), 18: ("tibbiyot", "medicine"),
      19: ("gumanitar", "law"), 20: ("gumanitar", "geography"), 21: ("gumanitar", "english"), 22: ("aniq", "math"), 23: ("aniq", "chemistry"),
      24: ("gumanitar", "languages"), 25: ("texnik", "medicine"), 26: ("texnik", "engineering"), 27: ("aniq", "biology"),
      28: ("tibbiyot", "medicine"), 29: ("gumanitar", "languages"), 30: ("sanat", "architecture"), 31: ("gumanitar", "history")}
for r in seed["Direction"]:
    r["fields"]["category"], r["fields"]["icon"] = CI[r["ref"]]
    r.pop("_frontend_hint", None)

# 4. Subject (временно, без TrackSubject/материалов/Instruction)
seed["Subject"] = [
    {"ref": "math", "fields": {"name_uz": "Matematika", "name_ru": "Математика", "name_en": "Mathematics", "icon": "calc"}},
    {"ref": "english", "fields": {"name_uz": "Ingliz tili", "name_ru": "Английский язык", "name_en": "English", "icon": "lang"}},
    {"ref": "fizika", "fields": {"name_uz": "Fizika", "name_ru": "Физика", "name_en": "Physics", "icon": "atom"}},
    {"ref": "logika", "fields": {"name_uz": "Logika", "name_ru": "Логика", "name_en": "Logic", "icon": "brain"}},
]

# 5. Логотипы: файл в static/images/universities/logos/, в БД путь universities/logos/<файл>
LOGO = {"WESTMINSTER": "wiut.png", "INHA": "inha.jpg", "WEBSTER": "webster.svg", "MDIST": "mdis.webp", "AMITY": "amity.webp",
        "BMU": "bmu.svg", "NEWUU": "newuu.svg", "CAU": "cau.webp", "KIUT": "kiut.webp", "TURIN": "ttpu.webp"}
SLUG = {"WESTMINSTER": "wiut", "INHA": "inha", "WEBSTER": "webster", "MDIST": "mdis", "AMITY": "amity",
        "BMU": "bmu", "NEWUU": "newuu", "CAU": "cau", "KIUT": "kiut", "TURIN": "ttpu"}
for r in seed["University"]:
    r["fields"]["logo"] = "universities/logos/" + LOGO[r["ref"]]
    r["_logo_source"] = "static/images/universities/logos/" + LOGO[r["ref"]]
    r["_front_slug"] = SLUG[r["ref"]]

# 6. students_count (предоставила Amina 2026-12-12)
STUDENTS = {"INHA": 2304, "WEBSTER": 6800, "MDIST": 5000, "BMU": 1500, "KIUT": 47403}
for r in seed["University"]:
    if r["ref"] in STUDENTS:
        r["fields"]["students_count"] = STUDENTS[r["ref"]]
        r["_confidence"] = r.get("_confidence", "") + "; students_count — данные Amina (2026-12-12)"

lo = seed["_readme"]["load_order"]
if "Subject" not in lo:
    lo.insert(lo.index("QuestionTopic"), "Subject")
seed["_readme"]["not_included"] = "TrackSubject, TopicMaterial, Instruction, ExamSubjectRule — пока не трогаем (Subject добавлены временно: math, english, fizika, logika)."
P.write_text(json.dumps(seed, ensure_ascii=False, indent=1), encoding="utf-8")
print({k: len(v) for k, v in seed.items() if isinstance(v, list)})
