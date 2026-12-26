# -*- coding: utf-8 -*-
"""Добавляет в core/seed/unigo-notion-by-models.json секции TrackSubject и Instruction.

ВРЕМЕННЫЕ ОДИНАКОВЫЕ данные для ВСЕХ программ (UniversityTrack): 4 предмета
(math, fizika, logika, english) и пошаговая инструкция к каждому учебному
материалу (TopicMaterial) на uz/ru/en. Тексты общие и не содержат фактов о
конкретных вузах. Скрипт идемпотентен (секции перезаписываются целиком).
Запуск: python core/seed/add_subjects_instructions.py
"""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SEED = HERE / "unigo-notion-by-models.json"
L = ("uz", "ru", "en")

# (ref предмета, order, goal_chip, target_level, avg_completion_time) на uz/ru/en
SUBJECTS = [
    ("math", 1,
     dict(uz="Asosiy fan", ru="Основной предмет", en="Core subject"),
     dict(uz="Algebra, funksiyalar, geometriya va ehtimollik asoslari", ru="Алгебра, функции, геометрия и основы вероятности", en="Algebra, functions, geometry and basic probability"),
     dict(uz="8-10 hafta", ru="8-10 недель", en="8-10 weeks")),
    ("fizika", 2,
     dict(uz="Tabiiy fan", ru="Естественная наука", en="Natural science"),
     dict(uz="Mexanika, elektr va issiqlik asoslari", ru="Основы механики, электричества и тепла", en="Mechanics, electricity and heat basics"),
     dict(uz="6-8 hafta", ru="6-8 недель", en="6-8 weeks")),
    ("logika", 3,
     dict(uz="Fikrlash qobiliyati", ru="Логическое мышление", en="Reasoning skills"),
     dict(uz="Mantiqiy masalalar, qonuniyatlarni topish, tezkor fikrlash", ru="Логические задачи, поиск закономерностей, быстрый разбор условий", en="Logic puzzles, pattern finding, quick analysis"),
     dict(uz="4-6 hafta", ru="4-6 недель", en="4-6 weeks")),
    ("english", 4,
     dict(uz="Til darajasi", ru="Уровень языка", en="Language level"),
     dict(uz="Grammatika, lug'at, o'qish va tinglab tushunish", ru="Грамматика, лексика, чтение и аудирование", en="Grammar, vocabulary, reading and listening"),
     dict(uz="8-12 hafta", ru="8-12 недель", en="8-12 weeks")),
]

# Шаги инструкции: STEPS[предмет][язык материала] = [(заголовок, описание), ...]
STEPS = {
    "math": {
        "uz": [
            ("Mavzular ro'yxatini tuzing", "Algebra, funksiyalar, geometriya va ehtimollik bo'yicha o'z bilim darajangizni baholab, zaif mavzularni belgilab chiqing."),
            ("Video darslarni ko'ring", "Har bir mavzuni bitta video dars bilan boshlang. Ko'rayotganda formulalar va misollarni daftarga yozib boring."),
            ("Kitobdan mashq qiling", "Mavzuga oid masalalarni oddiydan murakkabga qarab yeching. Xatolarni alohida ro'yxatga yozing."),
            ("Namunaviy testni ishlang", "Vaqtni cheklab sinov testini bajaring, so'ng xatolar tahliliga qaytib, tushunmagan joylarni qayta o'rganing."),
        ],
        "ru": [
            ("Составьте список тем", "Оцените свой уровень по алгебре, функциям, геометрии и вероятности и отметьте слабые темы."),
            ("Посмотрите видеоуроки", "Начинайте каждую тему с одного видеоурока. Формулы и примеры записывайте в тетрадь."),
            ("Потренируйтесь по учебнику", "Решайте задачи по теме от простых к сложным. Ошибки выписывайте в отдельный список."),
            ("Пройдите пробный тест", "Решите тест с ограничением по времени, затем разберите ошибки и повторите непонятные места."),
        ],
        "en": [
            ("List your topics", "Rate your level in algebra, functions, geometry and probability, and mark the topics you find hardest."),
            ("Watch the video lessons", "Start each topic with one video lesson. Write down formulas and worked examples as you watch."),
            ("Practise from the book", "Solve problems on the topic from easy to hard. Keep a separate list of your mistakes."),
            ("Take a sample test", "Do a timed practice test, then review every mistake and revisit the parts you did not understand."),
        ],
    },
    "fizika": {
        "uz": [
            ("Asosiy tushunchalarni takrorlang", "Tezlik, kuch, energiya, tok kuchi va harorat kabi tushunchalar va ularning birliklarini eslang."),
            ("Video darslarni ko'ring", "Mexanika, elektr va issiqlik mavzularini ketma-ket ko'ring. Har bir qonunni o'z so'zingiz bilan qisqacha yozing."),
            ("Formulalarni mashq bilan mustahkamlang", "Formulani yodlash o'rniga, uni masalada qo'llang. Birliklarni tekshirishni odat qiling."),
            ("Namunaviy testni ishlang", "Sinov testini vaqt bilan bajaring va noto'g'ri javoblar tahlilini o'qib chiqing."),
        ],
        "ru": [
            ("Повторите базовые понятия", "Вспомните скорость, силу, энергию, силу тока, температуру и их единицы измерения."),
            ("Посмотрите видеоуроки", "Идите по темам механики, электричества и тепла по порядку. Каждый закон кратко записывайте своими словами."),
            ("Закрепите формулы задачами", "Не заучивайте формулу, а применяйте её в задаче. Привыкайте проверять единицы измерения."),
            ("Пройдите пробный тест", "Решите тест на время и внимательно прочитайте разбор неверных ответов."),
        ],
        "en": [
            ("Review the basic concepts", "Refresh speed, force, energy, current and temperature, along with their units of measurement."),
            ("Watch the video lessons", "Go through mechanics, electricity and heat in order. Summarise each law in your own words."),
            ("Fix formulas with practice", "Instead of memorising a formula, apply it in a problem. Make checking units a habit."),
            ("Take a sample test", "Do a timed practice test and read the explanations for every wrong answer."),
        ],
    },
    "logika": {
        "uz": [
            ("Savol turlari bilan tanishing", "Ketma-ketliklar, qonuniyatlar, mantiqiy xulosa va shartli masalalar qanday berilishini ko'rib chiqing."),
            ("Video darslarni ko'ring", "Har bir tur uchun yechish usulini o'rganing: shartni bo'laklarga ajratish, jadval va chizma tuzish."),
            ("Har kuni qisqa mashq qiling", "Kuniga 10-15 daqiqa masala yeching. Tezlik emas, avval to'g'ri fikrlash yo'lini mustahkamlang."),
            ("Namunaviy testni ishlang", "Sinov testidan so'ng xatolar tahlilini o'qing va qaysi turdagi masalalar qiyin bo'lganini aniqlang."),
        ],
        "ru": [
            ("Познакомьтесь с типами заданий", "Разберите, как формулируются последовательности, закономерности, логические выводы и задачи с условиями."),
            ("Посмотрите видеоуроки", "Для каждого типа освойте приём решения: разбор условия на части, таблица, схема."),
            ("Тренируйтесь понемногу каждый день", "Решайте задачи по 10-15 минут в день. Сначала закрепите ход рассуждения, скорость придёт позже."),
            ("Пройдите пробный тест", "После теста прочитайте разбор ошибок и определите, какие типы заданий даются труднее всего."),
        ],
        "en": [
            ("Meet the question types", "Look at how sequences, patterns, logical deductions and conditional puzzles are usually phrased."),
            ("Watch the video lessons", "Learn one solving method per type: splitting the statement into parts, tables and diagrams."),
            ("Practise a little every day", "Solve puzzles for 10-15 minutes a day. Build correct reasoning first; speed comes later."),
            ("Take a sample test", "After the test, read the explanations and find out which question types are hardest for you."),
        ],
    },
    "english": {
        "uz": [
            ("Darajangizni aniqlang", "Grammatika, lug'at, o'qish va tinglab tushunish bo'yicha qisqa sinovdan o'tib, kuchli va zaif tomonlarni belgilang."),
            ("Video darslarni ko'ring", "Grammatika mavzularini ketma-ket o'rganing. Har dars so'ng 10 ta yangi so'zni misol gaplar bilan yozib oling."),
            ("O'qish va tinglashni mashq qiling", "Har kuni qisqa matn o'qing va audio tinglang. Notanish so'zlarni kontekstdan tushunishga harakat qiling."),
            ("Namunaviy testni ishlang", "Sinov testini bajaring va xatolar tahlilidagi qoidalarni qayta takrorlang."),
        ],
        "ru": [
            ("Определите свой уровень", "Пройдите короткую проверку по грамматике, лексике, чтению и аудированию и отметьте сильные и слабые стороны."),
            ("Посмотрите видеоуроки", "Изучайте грамматические темы по порядку. После каждого урока выписывайте 10 новых слов с примерами."),
            ("Тренируйте чтение и аудирование", "Каждый день читайте короткий текст и слушайте аудио. Старайтесь понимать незнакомые слова из контекста."),
            ("Пройдите пробный тест", "Выполните тест и повторите правила из разбора ошибок."),
        ],
        "en": [
            ("Find your level", "Take a short check covering grammar, vocabulary, reading and listening, and note your strengths and weak spots."),
            ("Watch the video lessons", "Study grammar topics in order. After each lesson, write down 10 new words with example sentences."),
            ("Practise reading and listening", "Read a short text and listen to audio every day. Try to guess unfamiliar words from context."),
            ("Take a sample test", "Complete a practice test and revise the rules shown in the explanations of your mistakes."),
        ],
    },
}


def main():
    seed = json.loads(SEED.read_text(encoding="utf-8"))

    # TrackSubject: все предметы для каждой программы
    rows = []
    for t in seed["UniversityTrack"]:
        for ref, order, chip, level, time in SUBJECTS:
            f = {"university_track": t["ref"], "subject": ref, "order": order}
            for l in L:
                f["goal_chip_" + l] = chip[l]
                f["target_level_" + l] = level[l]
                f["avg_completion_time_" + l] = time[l]
            rows.append({"ref": "%s|%s" % (t["ref"], ref), "fields": f})
    seed["TrackSubject"] = rows

    # Instruction: шаги для каждого учебного материала (язык шагов = язык материала)
    steps = []
    for m in seed["TopicMaterial"]:
        subject, lang = m["fields"]["subject"], m["fields"]["language"]
        for n, (title, desc) in enumerate(STEPS[subject][lang], 1):
            steps.append({"ref": "%s#%d" % (m["ref"], n),
                          "fields": {"topic_material": m["ref"], "num": n, "title": title, "desc": desc}})
    seed["Instruction"] = steps

    order = [s for s in seed["_readme"]["load_order"] if s not in ("TrackSubject", "Instruction")]
    order.insert(order.index("Subject") + 1, "TrackSubject")
    order.append("Instruction")  # после TopicMaterial
    seed["_readme"]["load_order"] = order
    seed["_readme"]["temporary_subjects_instructions"] = (
        "TrackSubject (4 предмета на каждую программу) и Instruction (4 шага на каждый материал) — временные "
        "одинаковые данные, генерируются core/seed/add_subjects_instructions.py. Потом заменить реальными.")
    SEED.write_text(json.dumps(seed, ensure_ascii=False, indent=1), encoding="utf-8")
    print({k: len(v) for k, v in seed.items() if isinstance(v, list)})


if __name__ == "__main__":
    main()
