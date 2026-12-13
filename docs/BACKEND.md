# Backend UniGo: как это работает и как подключить

Документ для человека, который делает frontend и не обязан знать backend. Ветка `claude`. Всё ниже сверено с кодом: `core/models/*`, `core/admin/*`, `core/views.py`, `core/urls.py`, `src/settings.py`, шаблоны `templates/qabul_uz_full_multipage_site/*.html`, `static/js/*`, `core/seed/unigo-notion-by-models.json`. Seed я загрузил в пустую временную базу (чтобы проверить, что он вообще грузится): все 12 моделей загрузились без ошибок, счётчики совпали (31 направление, 10 вузов, 31 факультет, 137 программ, 65 профессий, 6 вопросов, 26 ответов, 23 шага).

## Статус (после PR 9)

Backend подключён: направления, вузы, программы, предметы, материалы, инструкция и пробный экзамен читаются из БД (серверный рендер плюс `GET /api/exam/<id>/sample/`), заявки идут в `POST /api/lead/`. Моки `SQL_DB`, `templates/t/`, архивы и неподключённые файлы удалены. Исходный файл вопросов лежит в `core/seed/sample-exam.json` (источник для seed и сверочного теста). Пробный экзамен редактируется в админке (порядок вопросов `order`, варианты, шаги, переводы); повторный `load_unigo_seed` не затирает существующие записи экзамена, перезапись только с `--overwrite-exam`. Разделы ниже описывают состояние до подключения и план, они сохранены как история решений.

## 0. Коротко

- Сейчас сайт **не использует базу**. Все страницы (кроме формы заявки `/api/lead/`) рисуются из JS-моков: `SQL_DB` в `static/js/app.js` и массивы `PROGRAMS`, `UNI_PAGE` внутри самих шаблонов. Модели, админка и seed готовы, но не соединены со страницами.
- «Подключить backend» = заменить моки данными из БД, ничего не переписывая в дизайне.
- **Рекомендация: серверный рендер (Django-шаблоны), а не REST API.** Данных мало (31 направление, 10 вузов, 137 программ), переводы уже делает `modeltranslation` на сервере, страницы должны индексироваться поисковиками, а JS-фильтры (поиск, чипы) спокойно работают поверх готовой разметки. JSON-эндпоинты нужны всего двум местам: заявка (уже есть) и вопросы пробного экзамена (появится на втором этапе).
- Первый шаг не меняет ни одной страницы: команда `load_unigo_seed`, которая кладёт seed в БД и копирует логотипы/фон в `media/`.
- Главная опасность: **ID в моках не совпадают с ID в БД** (в моке 4 направления, в seed 31; в моке 6 вузов, в seed 10, и это другие вузы). Подробно в разделе 12.

## 1. Как устроена система целиком

Путь одного запроса, например «открыть список направлений на русском»:

```
Браузер  GET /directions.html            (cookie qb_lang=ru)
   │
   ▼
Django: middleware
   │  LocaleMiddleware читает cookie qb_lang → включает русский язык на время запроса
   ▼
core/urls.py          path("directions.html", views.directions)       ← «какая функция отвечает за адрес»
   │
   ▼
core/views.py         def directions(request):                          ← «достань данные и отдай шаблону»
   │                      qs = Direction.objects.annotate(...)          ← ORM = Python вместо SQL
   ▼
core/models/*.py      Direction → таблица direction                     ← модель = таблица в базе
   │                      direction.name  → колонка name_ru (modeltranslation подставляет сам)
   ▼
templates/...directions.html   {% for d in directions %} ... {% endfor %}  ← шаблон = готовый HTML
   │
   ▼
Браузер получает готовый HTML (+ JS для поиска/фильтра/анимаций)
```

Словарь:

| Слово | Что это в нашем проекте |
|---|---|
| Модель | Python-класс = таблица БД (`core/models/*.py`). Всего 17 моделей, включая `Lead`. |
| Миграция | Файл, по которому Django создаёт/меняет таблицы (`core/migrations/0001…0008`). Применяется `python manage.py migrate`. |
| ORM | Способ писать запросы к БД на Python: `University.objects.filter(...)`. |
| View | Функция в `core/views.py`: получает запрос, возвращает страницу или JSON. |
| URL | Таблица «адрес → view» (`core/urls.py`). |
| Шаблон | HTML с вставками `{{ ... }}` и `{% ... %}`. |
| Админка | Готовый сайт `/admin/`, через который контент-менеджер правит данные без кода. |
| Seed | Начальные данные (JSON), которые надо один раз загрузить в БД. |
| static | Файлы кода и картинки сайта (`static/`): css, js, иконки, логотипы. Лежат в git. |
| media | Файлы, которые загружают через админку (`media/`): логотипы вузов, PDF-книги, фоны. В git не лежат. |

## 2. Что есть сейчас

| Часть | Состояние |
|---|---|
| `core/models/` | Готово: `university.py` (Direction, DirectionJob, University, Faculty, UniversityTrack), `subjectMaterial.py` (Subject, TrackSubject, TopicMaterial, Instruction), `exam.py` (EntranceExam, ExamSubjectRule), `testing.py` (SampleTest, QuestionTopic, SampleQuestion, SampleAnswer, Analiz_Steps), `lead.py` (Lead). Схема связей в `docs/MODELS.md`. |
| `core/translation.py` | Переводимые поля (`_uz/_ru/_en`), fallback uz → ru → en. |
| `core/admin/` | Готова для всех моделей, с вкладками языков и инлайнами (профессии у направления, предметы у программы, факультеты у вуза). |
| `core/views.py` | 12 view, которые только отдают HTML (`render(request, "…html")`) **без данных**, плюс `lead_create` (сохраняет заявку). |
| Шаблоны | Готовый дизайн, данные берут из JS (`SQL_DB`, `PROGRAMS`, `UNI_PAGE`, `PROG_UNIS`). |
| Переводы интерфейса | `static/i18n/{uz,ru,en}.json` + `i18n.js`; словарь вшивается в `<head>`. |
| Seed | `core/seed/unigo-notion-by-models.json`, в БД **не загружался**, команды загрузки нет. |
| `src/settings.py` | Режим разработки: `DEBUG=True`, ключ в коде, SQLite, `ALLOWED_HOSTS=[]`. Для продакшена не готов (раздел 11). |

## 3. Модели простыми словами

```
Direction (31)  ──< UniversityTrack (137) >── University (10)
   │ jobs                │  │                      │ faculties
DirectionJob (65)        │  └── Faculty (31, необязательно) ──┘
                         │
                         ├──< TrackSubject >── Subject (4)        «какие предметы на программе, уровень, срок»
                         └──<M2M>── EntranceExam (1: TIL)
                                       ├──< ExamSubjectRule >── Subject    «сколько вопросов по предмету»
                                       └──< SampleTest (1) ──< SampleQuestion (6) ──< SampleAnswer (26)
                                                                     │  └──< Analiz_Steps (23)
                                                                     └── QuestionTopic (6)
Subject ──< TopicMaterial (по языку) ──< Instruction (шаги)         «видео + PDF + шаги подготовки»
Lead                                                                «заявки с формы курса»
```

Центральная модель — **UniversityTrack (программа)**: «вуз + направление + название + сроки + фон». Направление — это общая профессия («Кибербезопасность»), программа — конкретное предложение вуза («INHA: Cyber Security»). Страница направления = «все программы этого направления», страница вуза = «все программы этого вуза».

Что хранится в каждой модели и какие поля переводятся — в `docs/MODELS.md`. Ключевые правила:

- Поля с 🌐 хранятся в 3 колонках: `name_uz`, `name_ru`, `name_en`. В коде пишем просто `direction.name`, Django отдаёт значение на языке запроса.
- `TopicMaterial.language` — это язык самого учебного материала (видео на узбекском), а не язык интерфейса. Поэтому материал не переводится, а создаётся отдельной строкой на каждый язык.
- Картинки в БД — путь внутри `media/` (например `universities/logos/wiut.png`), а не сам файл.

## 4. Страница за страницей: что нужно, откуда брать

Обозначения: «сейчас» — откуда страница берёт данные сегодня.

### 4.1. Главная `index.html` (URL `/`)
- Сейчас: статичная, два блока-ссылки. Тексты «12 направлений • …» и «10 университетов • …» лежат в i18n как жёсткие строки (`home_dir_meta`, `home_uni_meta`).
- Из БД: два числа — `Direction.objects.count()` (31) и `University.objects.count()` (10).
- Как: view передаёт `directions_count`, `universities_count`; в i18n-ключах заменить цифры на `{n}` (`data-i18n-args`).
- Ссылки сейчас ведут на `directions.html?mode=direction&id=muhandislik` — параметры не используются, можно убрать.

### 4.2. Направления `directions.html`
- Сейчас: `SQL_DB.directions` (4 штуки), поиск по названию и фильтр по `category`.
- Нужно: id, name, short_desc, category, icon + число вузов.
- Запрос (один SQL):
  ```python
  Direction.objects.annotate(
      uni_count=Count("tracks__university", distinct=True),
      program_count=Count("tracks", distinct=True),
  ).order_by("id")
  ```
- Шаблон рисует строки, каждая с `data-cat="{{ d.category }}"` и `data-search="{{ d.name_uz }} {{ d.name_ru }} {{ d.name_en }}"`. Поиск и чипы остаются в JS, но скрывают/показывают готовые строки (31 строка, нагрузки нет). Чип «Tibbiyot» заработает сам: в seed 4 направления с `category=tibbiyot`.
- Иконка: `d.icon` — ключ для `UG_MEDIA.tile(...)`. Цвет иконки в модели нет (раздел 12, п. 5).

### 4.3. Направление `direction-detail.html?id=N`
- Сейчас: направление из `SQL_DB` (по умолчанию `id=3` = IT), список программ — массивы `PROGRAMS` и `PROG_UNIS` в самом шаблоне (5 программ, 3 вуза, сроки, описания), цифры «3 университета / 5 программ» в hero записаны руками.
- Нужно: направление (name, short_desc, desc, bg_img), его профессии, его программы с вузом.
- Запросы:
  ```python
  direction = get_object_or_404(Direction, pk=pk)
  jobs = direction.jobs.all()                                   # DirectionJob, уже с order
  tracks = (direction.tracks
            .select_related("university", "faculty")
            .order_by("university__name", "track_name"))
  uni_count = tracks.values("university").distinct().count()
  ```
- Чипы вузов («TTPU (2)», «INHA (1)») собираются в шаблоне из `tracks`; фильтрация — JS по `data-uni`.
- Фон hero: `direction.bg_img.url`, если пусто — запасной (сейчас жёстко `it_direction_bg.jfif`).

### 4.4. Университеты `universities.html`
- Сейчас: `SQL_DB.universities` (6 вузов; в моке есть TATU, а в seed нет TATU), поиск по названию и стране.
- Нужно: id, name, short_name, country, desc, website_url, logo + число факультетов и направлений.
- Запрос:
  ```python
  University.objects.annotate(
      faculties_count=Count("faculties", distinct=True),
      directions_count=Count("tracks__direction", distinct=True),
  ).order_by("name")
  ```
  Без `annotate` на 10 вузов выходит 11 запросов (проверено), с ним один.
- Значок-бейдж (`badge_text`, `badge_bg`) — в модели нет; логотип берётся из `university.logo`, если нет — монограмма из `short_name`.

### 4.5. Вуз `university-detail.html?id=N`
- Сейчас: объект `UNI_PAGE` в шаблоне (только 3 вуза: ttpu, inha, amity), программы — массив `UNI_PROGRAMS` (5 программ), страница показывает «ttpu» при любом незнакомом `id`.
- Нужно: вуз (name, desc, location, phone, website_url, logo, bg, students_count), его программы, экзамен каждой программы.
- Запросы:
  ```python
  university = get_object_or_404(University, pk=pk)
  tracks = (university.tracks
            .select_related("direction", "faculty")
            .prefetch_related("entrance_exams")
            .order_by("faculty__order", "track_name"))
  ```
- Факультеты на дизайне отдельно не показаны (только счётчик «N факультетов»). У INHA, например, 1 факультет «UK Program» + «Italy Program» + корейские. Группировка программ по факультетам возможна, но в макете её нет, поэтому не делаем без вашего решения.
- Строка «Экзамен: TIL (Математика, Физика, Логика)» сейчас лежит текстом в моке. В БД экзамен есть только у 12 программ TTPU (`track.entrance_exams`), у остальных 125 программ строки не будет. Нужно решение (раздел 13).

### 4.6. Программа `track-detail.html?id=N`
- Сейчас: **всегда программа №1** (`SQL_DB.universityTracks.find(tr => tr.id === 1)`), заголовок «Turin Polytechnic», телефон, сайт polito.it, путь обучения «1 год Foundation + 3 года» записаны в HTML руками. Параметр `?id` из списков игнорируется.
- Нужно: программа (track_name, desc, foundation_years, bachelor_years, bg_img), её вуз и направление, предметы `TrackSubject` (target_level, goal_chip, avg_completion_time) с `Subject`, экзамен.
- Запрос:
  ```python
  track = get_object_or_404(
      UniversityTrack.objects.select_related("university", "direction", "faculty"), pk=pk)
  track_subjects = track.track_subjects.select_related("subject")   # уже отсортированы по order
  exam = track.entrance_exams.first()
  ```
- Все «одинаковые на странице» куски (`data-track-name`, `data-track-dir`, `data-track-years`) заполняются шаблоном; JS-функции `renderTrackData` и глобальный обработчик в `app.js` (он ставит `track_name` программы №1 на любую страницу с `data-track-name`) удаляются.
- Шаг «Foundation» рисуем только если `foundation_years > 0`. В seed у всех 137 программ `foundation_years=0`, `bachelor_years=4` (решение Amina), то есть блок Foundation у программ из seed не появится, пока вы не заполните сроки в админке.
- Ссылки дальше по цепочке (в `exam_instructions`, `subject_language`) должны нести номер программы: `?track=N`.

### 4.7. Язык материалов `subject-language.html?subjectId=N`
- Сейчас: название предмета из `SQL_DB.subjects`, выбор языка сохраняется в `localStorage` (`qabul_mat_lang`).
- Из БД: `Subject` по `subjectId` + список языков, для которых есть `TopicMaterial` (чтобы не предлагать язык без материалов).
- `localStorage` для выбора языка можно оставить: аккаунтов нет, выбор живёт в браузере.

### 4.8. Материалы `subject-materials.html?subjectId=N`
- Сейчас: `SQL_DB.topicMaterials[1][lang]` (жёстко предмет №1, математика, TTPU), цели предмета берутся из первой строки `trackSubjects`.
- Нужно: `TopicMaterial` (subject + language): youtube_url, video_count, video_desc, book_pdf, pdf_desc, + `Instruction` по порядку `num`; `TrackSubject` (target_level, avg_completion_time) для чипов.
- Запрос:
  ```python
  material = (TopicMaterial.objects
              .filter(subject_id=subject_id, language=lang)
              .prefetch_related("instructions").first())
  track_subject = TrackSubject.objects.filter(subject_id=subject_id, university_track_id=track_id).first()
  ```
- Размер PDF («12 MB • PDF») считается из файла: `book_pdf.size` (фильтр `filesizeformat`).
- **Данных нет:** в seed нет ни `TopicMaterial`, ни `Instruction`, ни `TrackSubject`. Сначала их надо завести в админке или в seed (раздел 13).
- Отметки пройденных шагов («completedSteps») остаются в `localStorage`: пользователей нет, хранить на сервере нечего.

### 4.9. Инструкция к экзамену `exam-instructions.html`
- Сейчас: число вопросов, минуты, баллы из `static/data/sample-exam.json` (`config`), предупреждение «не отмечайте наугад» — из `SQL_DB.entranceExam.warning` (в модели поля `warning` нет).
- Из БД: `EntranceExam` (duration_minutes, total_questions, correct_points, penalty_points, desc).
- Предупреждение можно собрать из ключа i18n и штрафа: `t('ei_warn', {penalty: ...})`, тогда новое поле не нужно.

### 4.10. Пробный экзамен `exam-format.html` и результат `result.html`
Подробно в разделе 8. Кратко: вопросы сейчас читаются из `static/data/sample-exam.json`, ответы пользователя и результат живут в `sessionStorage`/`localStorage` браузера. Серверу для прохождения теста ничего не нужно (нет аккаунтов и сохранения попыток).

### 4.11. Лендинг курса `prep-landing.html` (`/prep-course.html`)
- Сейчас: статический текст (ключи `lp_*`), форма заявки шлёт `POST /api/lead/` с `{name, phone, track}` (`prep-landing.js`, строка с `fetch`).
- Готово: view `lead_create`, модель `Lead`, админка заявок. Нужна доработка защиты (раздел 9).

## 5. API или серверный рендер

| | Серверный рендер (рекомендую) | REST API + JS рисует сам |
|---|---|---|
| Переводы | Уже работают: `modeltranslation` отдаёт текст на языке запроса | Нужно отдавать все три языка или принимать `?lang=` и ловить рассинхрон с cookie |
| Поисковики/SEO | Страница приходит готовой | Пустой каркас, контент рисуется JS |
| Объём правок | Вынуть данные из JS, вставить `{% for %}` (дизайн/CSS не меняется) | Новый слой сериализаторов + переписать рендер на `fetch` |
| Скорость первого показа | Мгновенно | Лишний круг запросов |
| Поиск/чипы | JS скрывает/показывает готовые карточки | JS фильтрует загруженный массив |
| Смена языка | Страница перезагружается (в `i18n.js` это уже предусмотрено режимом `reload`) | Без перезагрузки |

Единственное, что даёт API, — смена языка без перезагрузки, а это не требование. Поэтому: **серверный рендер везде**, кроме:
1. `POST /api/lead/` — уже есть.
2. `GET /api/exam/<id>/sample/` — отдаёт вопросы в том же формате, что `sample-exam.json` (этап 2, раздел 8).

Важно: при переходе страницы на данные из БД в шаблон добавляется
```django
{% block i18n_mode %}reload{% endblock %}
```
Сейчас ни один шаблон этот блок не переопределяет (я проверил `grep`), поэтому переключатель языка перерисовывает страницу «на месте» через `window.onLanguageChanged`. После перехода на БД без `reload` смена языка не поменяет данные из БД до ручного обновления.

## 6. Как загрузить seed

Готового кода загрузки нет. Seed устроен так: у каждой записи `ref` (натуральный ключ для связей внутри файла) и `fields` (точные поля модели, включая `name_uz/name_ru/name_en`). Загрузка идёт строго в порядке из `_readme.load_order`.

Код ниже я запускал на пустой базе (включая повторный запуск и `--reset`): он работает, все 12 таблиц заполнились, M2M у TIL связан с 12 программами TTPU.

Что надо учесть:
1. **Картинки.** В seed пути относительные к `media/`: `universities/logos/wiut.png` и `tracks/backgrounds/default-track-bg.jpg`. Файл должен физически лежать в `MEDIA_ROOT`, иначе в БД путь есть, а файла нет (404 на сайте). Логотипы лежат в `static/images/universities/logos/`, фон — `static/images/turin_bg.jpg`. Команда копирует их.
2. **ID.** После загрузки у записей будут обычные номера 1, 2, 3… (по порядку в файле). Поэтому ссылки в шаблонах строятся только от БД (`{{ d.pk }}`), а не от чисел из моков.
3. **Повторный запуск.** Команда отказывается работать, если в БД уже есть направления, пока не добавите `--reset` (он удаляет данные seed и грузит заново). Так случайно не задвоим 137 программ.
4. **Поля с подчёркиванием** (`_desc_basis`, `_sources`, `_confidence` и т. д.) — служебные пометки, в БД не идут. Они лежат вне блока `fields`, поэтому не мешают.

Код команды целиком (новый файл, три новые папки с `__init__.py` тоже нужны):

`core/management/__init__.py` — пустой файл.
`core/management/commands/__init__.py` — пустой файл.

`core/management/commands/load_unigo_seed.py` — было: нет файла; стало:
```python
import json
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from core import models

SEED_PATH = Path(settings.BASE_DIR) / "core" / "seed" / "unigo-notion-by-models.json"
STATIC_LOGOS = Path(settings.BASE_DIR) / "static" / "images" / "universities" / "logos"
STATIC_TRACK_BG = Path(settings.BASE_DIR) / "static" / "images" / "turin_bg.jpg"
TRACK_BG_NAME = "tracks/backgrounds/default-track-bg.jpg"

# (имя секции в файле, модель, {поле-ссылка: секция, на которую оно указывает}, {M2M-поле: секция})
STEPS = [
    ("Direction", models.Direction, {}, {}),
    ("DirectionJob", models.DirectionJob, {"direction": "Direction"}, {}),
    ("University", models.University, {}, {}),
    ("Faculty", models.Faculty, {"university": "University"}, {}),
    ("UniversityTrack", models.UniversityTrack,
     {"university": "University", "faculty": "Faculty", "direction": "Direction"}, {}),
    ("Subject", models.Subject, {}, {}),
    ("QuestionTopic", models.QuestionTopic, {}, {}),
    ("EntranceExam", models.EntranceExam, {}, {"university_tracks": "UniversityTrack"}),
    ("SampleTest", models.SampleTest, {"entrance_exam": "EntranceExam"}, {}),
    ("SampleQuestion", models.SampleQuestion,
     {"sample_test": "SampleTest", "topic": "QuestionTopic"}, {}),
    ("SampleAnswer", models.SampleAnswer, {"sample_question": "SampleQuestion"}, {}),
    ("Analiz_Steps", models.Analiz_Steps, {"question": "SampleQuestion"}, {}),
]

# Порядок удаления при --reset: сначала зависимые таблицы.
RESET_ORDER = [
    models.Analiz_Steps, models.SampleAnswer, models.SampleQuestion, models.SampleTest,
    models.EntranceExam, models.QuestionTopic, models.UniversityTrack, models.Faculty,
    models.University, models.DirectionJob, models.Direction, models.Subject,
]


class Command(BaseCommand):
    help = "Загружает core/seed/unigo-notion-by-models.json в базу и копирует логотипы/фон в media."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true",
                            help="Удалить данные seed-моделей и загрузить заново.")

    @transaction.atomic
    def handle(self, *args, **options):
        if not SEED_PATH.exists():
            raise CommandError(f"Нет файла {SEED_PATH}")
        if models.Direction.objects.exists():
            if not options["reset"]:
                raise CommandError("В базе уже есть направления. Запустите с --reset, чтобы загрузить заново.")
            for model in RESET_ORDER:
                model.objects.all().delete()

        data = json.loads(SEED_PATH.read_text(encoding="utf-8"))
        created = {}  # {секция: {ref: объект}}

        for section, model, links, many in STEPS:
            created[section] = {}
            for row in data[section]:
                fields = dict(row["fields"])
                for field_name, target_section in links.items():
                    ref = fields.pop(field_name, None)
                    fields[field_name] = created[target_section][ref] if ref is not None else None
                obj = model.objects.create(**fields)
                created[section][row["ref"]] = obj
                for field_name, target_section in many.items():
                    refs = row.get(field_name, [])
                    getattr(obj, field_name).set([created[target_section][r] for r in refs])
            self.stdout.write(f"{section}: {len(created[section])}")

        self.copy_media(data)
        self.stdout.write(self.style.SUCCESS("Seed загружен."))

    def copy_media(self, data):
        media_root = Path(settings.MEDIA_ROOT)
        for row in data["University"]:
            logo = row["fields"].get("logo")
            if logo:
                self.copy_file(STATIC_LOGOS / Path(logo).name, media_root / logo)
        self.copy_file(STATIC_TRACK_BG, media_root / TRACK_BG_NAME)

    def copy_file(self, source, target):
        if not source.exists():
            self.stderr.write(self.style.WARNING(f"Нет файла {source}"))
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
```
Запуск: `python manage.py migrate` затем `python manage.py load_unigo_seed`. Затем `createsuperuser` и проверка в `/admin/`.

Замечание: `.gitignore` содержит строку `migrations/`, из-за этого новые миграции не попадают в `git add` без `-f` (уже записано в заметках проекта). Для деплоя это опасно: на сервере не окажется миграций. Предлагаю в PR-2 убрать эту строку (существующие миграции уже отслеживаются).

## 7. Переводы

Два независимых слоя:
1. **Тексты интерфейса** (кнопки, подписи, заголовки): `static/i18n/{uz,ru,en}.json` и `i18n.js`. Разметка: `data-i18n="ключ"`. Новый текст = ключ во всех трёх файлах, тест `python manage.py test core` проверяет, что ключи совпадают.
2. **Данные из БД** (названия направлений, описания вузов, вопросы): `django-modeltranslation`. В БД `name_uz/name_ru/name_en`, в коде `obj.name`.

Как выбирается язык: cookie `qb_lang` (одна на Django и JS). `LocaleMiddleware` читает её, `LANGUAGE_CODE='uz'` по умолчанию, без cookie берётся `Accept-Language`. Если перевода нет, показывается следующий язык по цепочке uz → ru → en (`MODELTRANSLATION_FALLBACK_LANGUAGES`).

Что учесть при подключении:
- Страницы с данными из БД получают `{% block i18n_mode %}reload{% endblock %}`.
- Названия программ и факультетов в seed одинаковы на трёх языках (имена собственные), это нормально.
- `.values()`/`.annotate()` в `modeltranslation` возвращают значения на текущем языке (проверил: «Программная инженерия и компьютерные науки» при активном `ru`), отдельно переводить не нужно.
- Поиск по названию на странице должен идти по всем языкам (в `data-search` кладём три значения), иначе пользователь с русским интерфейсом не найдёт направление по узбекскому слову.
- Админка всегда русская (`AdminLanguageMiddleware`), контент редактируется во вкладках UZ/RU/EN.

## 8. Пробный экзамен и привязка к программам

**Что есть в БД:** `EntranceExam` (TIL) ↔ `UniversityTrack` через M2M `university_tracks` (миграция 0007), у экзамена `SampleTest` (1 шт. «Sample Try») → 6 `SampleQuestion` → 26 `SampleAnswer` (вариант с `is_correct=True` — верный, у неверных заполнено `why`) + 23 `Analiz_Steps` (шаги решения, `math` — формула TeX). Привязка: TIL ↔ 12 программ TTPU (решение Amina). Одним экзаменом могут пользоваться много программ, правка вопроса делается в одном месте.

**Что есть в front:** `static/data/sample-exam.json` с теми же 6 вопросами; `sample-exam.js` загружает файл и **повторяет пул до 40** (`total_questions`); экзамен 1 в 1 с `unigo (3).html`.

**Рекомендуемый путь (в два этапа):**
- Этап 1 (сейчас): оставить JSON источником вопросов, экзамен «как есть» (дизайн утверждён, ничего не ломаем). Из БД берём только `EntranceExam` для страницы инструкции (минуты, баллы, число вопросов).
- Этап 2: добавить `GET /api/exam/<exam_id>/sample/`, который собирает тот же JSON из БД (темы, вопросы, варианты, шаги, `why`), и в `sample-exam.js` поменять только `data-url`. Админ правит вопросы в админке, и они сразу попадают на сайт. Формат ответа должен совпасть байт в байт с `sample-exam.json`; проверка — тест, который сравнивает ответ эндпоинта с файлом.

Соответствие JSON ↔ модели:

| В `sample-exam.json` | В БД |
|---|---|
| `config.total_questions / duration_minutes / points_*` | `EntranceExam.total_questions / duration_minutes / correct_points / penalty_points` |
| `topics.<ключ>.icon / name` | `QuestionTopic.icon / name` |
| `questions[].text` (uz/ru/en) | `SampleQuestion.text_uz/ru/en` |
| `questions[].options[]` | `SampleAnswer.text`, порядок по `order` |
| `questions[].correct` (индекс) | индекс ответа с `is_correct=True` |
| `questions[].why[]` | `SampleAnswer.why` (у верного пусто) |
| `questions[].steps[]` (`text`, `math`) | `Analiz_Steps.text`, `math` по `step_num` |
| `questions[].image` (путь в static) | `SampleQuestion.img` (media). В seed у всех пусто: картинку вопроса про график нужно загрузить в админке или оставить путь в static |

Не сходится: в JS «правила предметов» дают 18+12+12 = **42** вопроса при `total_questions=40`, поэтому `ExamSubjectRule` в seed не создан. Нужно решение, сколько вопросов по каким предметам. Прохождение теста и результат остаются в браузере (`sessionStorage`/`localStorage`): аккаунтов нет, поэтому серверная модель попыток не нужна. Если захотите статистику («сколько человек прошли»), нужна модель `ExamAttempt`, добавляется отдельным PR.

## 9. Заявки (Lead)

Поток: форма на `prep-course.html` → `fetch POST /api/lead/` с JSON `{name, phone, track}` и заголовком `X-CSRFToken` → `lead_create` сохраняет `Lead` → в админке «Заявки» с галочкой `is_processed`.

Что проверить/усилить (PR-7):
- Телефон не валидируется на сервере (только «не пусто»). Нормализовать до цифр и проверить длину 9–15.
- Нет защиты от спама: добавить ограничение по IP (например, 5 заявок в час через кеш Django) и скрытое поле-ловушку (honeypot).
- Дубли: один телефон за 10 минут не создавать повторно.
- `track` принимает любую строку; ограничить списком значений курса.
- Уведомление менеджеру: сейчас заявка просто лежит в админке. Нужен канал (Telegram-бот или email). `MAILERS` в `settings.py` — не настройка Django (она игнорируется), правильное имя — `EMAIL_BACKEND`. Нужно ваше решение, куда слать.
- В ответ на ошибки возвращать понятный JSON (`{"ok": false, "error": "phone"}`), чтобы форма подсвечивала нужное поле.

## 10. Админка и авторизация

- Админка `/admin/` есть, готова: вкладки uz/ru/en, инлайны, списки, поиск. Для работы нужно `createsuperuser`.
- Контент-менеджерам создайте группу «Редакторы» с правами на модели `core`, без доступа к пользователям.
- Авторизации посетителей на сайте **нет и не нужно** на этом этапе: нет личного кабинета, прогресс хранится в браузере, заявки анонимные. Если позже понадобится личный кабинет (сохранять результаты экзамена), это отдельный большой этап.
- Админку на продакшене стоит спрятать под нестандартным адресом, включить сильные пароли и, лучше, 2FA.

## 11. Статика, медиа, деплой, безопасность

Статика (`static/`): css, js, иконки, логотипы; `collectstatic` собирает их в `staticfiles/`. Медиа (`media/`): загрузки через админку. Сейчас `src/urls.py` раздаёт их через `static(...)`, а этот способ работает **только при `DEBUG=True`**. На проде нужен nginx (или WhiteNoise для статики).

> **Сделано в PR 2:** настройки для сервера, заголовки, CSP, лимиты входа — см. [DEPLOY.md](DEPLOY.md). Таблица ниже — исходный план.

Что нужно изменить в `src/settings.py` до публикации (PR-2):

| Было | Стало |
|---|---|
| `SECRET_KEY = 'django-insecure-…'` в коде | `SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]` |
| `DEBUG = True` | `DEBUG = os.environ.get("DJANGO_DEBUG") == "1"` |
| `ALLOWED_HOSTS = []` | `os.environ["DJANGO_ALLOWED_HOSTS"].split(",")` |
| SQLite | PostgreSQL через переменные окружения (SQLite годится только для демонстрации: один писатель, неудобные бэкапы) |
| нет | `CSRF_TRUSTED_ORIGINS`, `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_SECONDS` (только при `DEBUG=False`) |
| нет | `LOGGING` (ошибки в файл/stdout), `EMAIL_BACKEND` для писем админам |
| `MAILERS = {…}` | удалить (не используется Django) |
| `.gitignore`: `migrations/` | удалить строку, миграции должны попадать на сервер |

Схема деплоя: gunicorn (приложение) → nginx (статика, `/media/`, HTTPS через Let's Encrypt) → PostgreSQL. Команды при каждом релизе: `pip install -r requirements.txt`, `python manage.py migrate`, `python manage.py collectstatic --noinput`, перезапуск gunicorn. Бэкапы: база (`pg_dump` раз в сутки) и папка `media/`.

Безопасность коротко:
- XSS: Django-шаблоны экранируют вывод сами; JS-эскейп `escapeHTML` в `app.js` остаётся для JS-рендера. Не использовать `|safe` для данных из админки.
- CSRF: включён; форма лида отправляет токен.
- Загрузки: ограничить размер и тип `book_pdf` и картинок (валидаторы), Pillow уже в `requirements.txt`.
- Внешние ресурсы: на лендинге картинки с `images.unsplash.com`, шрифты с `fonts.googleapis.com`; на проде лучше скачать их к себе (скорость, приватность).
- Секреты только в переменных окружения, `.env` в `.gitignore` уже есть.

## 12. Что не сходится между моками и моделями

| № | Расхождение | Что делаем |
|---|---|---|
| 1 | **ID направлений.** Мок: 1 Инженерия, 2 AD, 3 IT, 4 Экономика (4 шт.). Seed: 31 направление, 1 = «Программная инженерия и компьютерные науки», 3 = «Кибербезопасность». Страница направления по умолчанию открывает `id=3` («IT» в моке). | Брать id только из БД; при пустом/несуществующем `id` — 404, главная ведёт на список. Ссылки `?id=muhandislik` убрать. |
| 2 | **ID вузов.** Мок: 6 вузов (TTPU, INHA, TATU, WIUT, MDIS, Webster), `media.js` держит ещё 11 жёстко прошитых ID. Seed: 10 вузов (WIUT, INHA, Webster, MDIST, Amity, BMU, NewUU, CAU, KIUT, TTPU), **TATU в seed нет**. Номера не совпадают (в моке TTPU=1, в БД TTPU=10). | Логотип брать из `university.logo`, а не из `UG_MEDIA.uniLogoUrl(id)`; `media.js` оставить только для иконок. |
| 3 | **Цифры записаны руками:** `uni_count`, `program_count`, `faculties_count`, `directions_count`, «3 университета / 5 программ» в hero, «12 направлений / 10 университетов» на главной. | Считать `annotate`/`count()`. |
| 4 | **Программы в моках только у IT** (5 штук в `PROGRAMS`/`UNI_PROGRAMS`); в seed 137 программ, по всем направлениям. | Брать из `UniversityTrack`. |
| 5 | **Поля мока, которых нет в моделях:** `icon_bg`, `icon_color` (Direction), `color`/`bg` (Subject), `badge_text`/`badge_bg` (University). | Решено ранее: у `Subject` нет цвета (цвет по порядку в шаблоне). То же для направлений: цвет иконки выбирать в шаблоне/`media.js` по `icon`. Бейдж вуза = `short_name`, цвет подложки по списку. Новых полей не нужно. |
| 6 | **Экзамен у программы.** Строка «Экзамен: …» в моке есть у всех 5 программ; в БД экзамен только у 12 программ TTPU. | Нужно решение: показывать строку только если у программы есть экзамен, либо добавить текстовое поле. |
| 7 | **Track-страница** всегда программа №1, жёсткие: «Turin Polytechnic», телефон, polito.it, путь «1+3». | Всё из `track` и `track.university`. |
| 8 | **Сроки.** В моке TTPU 1+3, в seed у всех программ 0+4 (решение Amina), поэтому блок Foundation не покажется. | Заполнить реальные сроки в админке. |
| 9 | **`app.js` глобально** подставляет `track_name` программы №1 в `[data-track-name]` на всех страницах (в том числе instructions и materials). | Удалить этот обработчик, имя программы подставляет шаблон. |
| 10 | **Предметы:** в seed 4 `Subject`, но нет `TrackSubject`, `TopicMaterial`, `Instruction`, `ExamSubjectRule`. Страницы «предметы программы» и «материалы» будут пустыми. | Данные ввести в админке или дописать в seed. |
| 11 | **Материалы:** в моке `video_meta` («42 video») и `pdf_meta` («12 MB • PDF») — готовые строки; в модели `video_count` и файл `book_pdf`. | Строки собирать из `video_count` и `book_pdf.size`. |
| 12 | **Поле `warning` у экзамена** (мок) в модели отсутствует. | Брать из i18n с подстановкой штрафа. |
| 13 | **Вопросы дважды:** JSON и БД. | Этап 1: JSON, этап 2: API из БД, тест-сверка (раздел 8). |
| 14 | **Вопросов 40, уникальных 6**; правила предметов дают 42. | Решение Amina: пул из 6 остаётся; число по предметам уточнить. |
| 15 | **Картинка вопроса** (график функций): в JSON путь в static, в seed `img` пустой. | Загрузить в админке или оставить static-путь. |
| 16 | **Переключатель языка** в шаблонах работает «на месте» (`onLanguageChanged`), а данные из БД так не поменяются. | `i18n_mode=reload` на всех страницах с БД. |
| 17 | **Мусор в репозитории:** `templates/t/` (старая копия сайта), `templates/*.zip`, пустой `templates/home.html`, неподключённый `static/js/page3.js`, `SQL_DB` в `app.js`. | Удалено в PR 9. |
| 18 | **Фоны:** `Direction.bg_img` и `University.bg` в seed пусты; у всех программ один временный фон (`turin_bg.jpg`). | Запасные картинки на сайте остаются; реальные фоны загружаются в админке. |

## 13. Пошаговый план и порядок PR

Каждый PR маленький и проверяемый; после каждого сайт работает.

| PR | Что делает | Риск | Как проверяю |
|---|---|---|---|
| 1. `load_unigo_seed` | Команда загрузки + копирование логотипов/фона в `media/`; тест, что после загрузки счётчики равны 31/65/10/31/137/… | Низкий: страницы не меняются | Тест на пустой тестовой БД, повторный запуск без `--reset` падает с понятной ошибкой |
| 2. Настройки для сервера | Переменные окружения, Postgres, `ALLOWED_HOSTS`, HTTPS-флаги, логирование, правка `.gitignore` | Средний: можно сломать локальный запуск | Запуск локально и с `DJANGO_DEBUG=0` (`manage.py check --deploy`) |
| 3. Списки: направления и вузы | `directions.html`, `universities.html` и главная берут данные из БД; `i18n_mode=reload`; логотип из `university.logo` | Средний: смена ID, фильтр «Tibbiyot» впервые непустой | Скриншоты 3 языков до/после, поиск по трём языкам, чипы категорий |
| 4. Детальные страницы | `direction-detail`, `university-detail`, `track-detail` из БД; `?track=N` по всей цепочке | **Высокий**: больше всего жёстко прошитого | Открыть все 137 программ (скриптом), нет 500 и пустых блоков; программа без факультета/фона |
| 5. Экзамен: инструкция | `exam-instructions` берёт параметры из `EntranceExam`; `exam-format/result` пока на JSON | Низкий | Экзамен идентичен оригиналу (сравнение скриншотов 1536×1024) |
| 6. Предметы и материалы | `TrackSubject`, `TopicMaterial`, `Instruction` в БД, страницы предметов/языка/материалов из БД | Средний: зависит от контента (нет данных) | Проверка с тестовыми данными, пустые состояния |
| 7. Заявки | Валидация, ограничение частоты, honeypot, уведомление | Средний | Тесты на дубли, спам, плохой телефон |
| 8. Экзамен из БД (этап 2) | `/api/exam/<id>/sample/`, сверочный тест с JSON | Средний: нельзя изменить экзамен | Тест «ответ API = sample-exam.json» |
| 9. Уборка | Удалить `SQL_DB`, `templates/t/`, zip, `page3.js`, `home.html` | Низкий | Тесты + прогон страниц |

Параллельно: PR 2 не зависит от остальных и нужен до публикации; PR 5–8 можно менять местами.

Общие меры безопасности: перед каждым PR резервная копия `db.sqlite3` (локально), миграции только вперёд, никаких изменений схемы без вашего подтверждения.

## 14. Вопросы к Amina (нужны до PR 3–6)

1. **Начинать с PR 1 (загрузчик seed)?** Он не меняет сайт.
2. **Экзамен у программ без TIL** (125 из 137): прячем строку «Экзамен» или добавляем текстовое поле «Как поступать» у программы?
3. **TATU** есть в моках и логотипах (`media.js`), в seed его нет. Добавлять вуз, убрать из `media.js` или оставить как есть?
4. **Предметы и материалы:** кто и когда вводит `TrackSubject`, `TopicMaterial`, `Instruction`? Без них страницы предметов пустые.
5. **Правила экзамена:** 18+12+12 = 42 при 40 вопросах. Какие числа по предметам правильные?
6. **Заявки:** куда слать уведомления (Telegram или email)?
7. **Хостинг:** где публикуем (свой сервер/VPS, облако)? От этого зависит PR 2.
8. **Показывать ли факультеты** на странице вуза (в макете их нет, в БД есть)?
