# Seed: что сделано и открытые решения (2026-12-12)

Файл: `core/seed/unigo-notion-by-models.json` (получается скриптом `core/seed/enrich_seed.py`). В БД ничего не грузилось, модели не менялись.

## Что внесено в seed
- **University.desc** (uz/ru/en) для 10 вузов. В описания вошли только факты из заметок и из проверенных источников; основа для каждого — в поле `_desc_basis` записи вуза. Число программ и факультетов посчитано по самому seed. Студенческие цифры взяты только там, где источник понятен (WIUT, Amity, CAU); для KIUT «40 000+» не использовано.
- **UniversityTrack.bg_img**: у всех 137 программ один временный путь `tracks/backgrounds/default-track-bg.jpg`. Загрузчик должен скопировать `static/images/turin_bg.jpg` в `media/tracks/backgrounds/default-track-bg.jpg` (это фото здания TTPU, оно же сейчас запасной фон на странице программы).
- **DirectionJob**: 65 записей из `jobs_*` направлений 1–23; поля `jobs_*` у Direction убраны.
- **statistics/achievements** убраны; фраза про диплом QMU дописана в `desc` двух программ BMU.
- **Пробный экзамен** из актуального `static/data/sample-exam.json`: QuestionTopic 6, EntranceExam 1, SampleTest 1, SampleQuestion 6, SampleAnswer 26, Analiz_Steps 23.
- `frontend_hint` направлений переименован в `_frontend_hint` (не поле модели, в БД не грузится).

## Важно про «40 вопросов»
В актуальном JS (и в оригинале `unigo (3).html`) уникальных вопросов **6**. «40» — это `TOTAL`: фронт повторяет пул из 6 вопросов циклом до 40 (`QUESTIONS = Array.from({length: TOTAL}, (_, i) => SAMPLES[i % SAMPLES.length])`). В seed поэтому 6 вопросов, а `EntranceExam.total_questions = 40`. Если нужны 40 разных вопросов — их нужно писать (34 новых). Старый мок в `templates/t/.../app.js` содержит 4 других вопроса и не используется.
Ещё расхождение: в JS правила экзамена `rules` дают 18+12+12 = 42 вопроса при `total_questions = 40`.

## Решения, которые за Amina

### 1. Категория медицины (Direction.category)
Сейчас 4 значения: `texnik`, `aniq`, `sanat`, `gumanitar` (на странице направлений — фильтры Texnik / Aniq fanlar (IT) / San'at va Arxitektura / Iqtisodiyot). Медицина (16 Умумий тиббиёт, 17 Стоматология, 18 Высшее сестринское дело, 28 Косметология) и естественные науки (22, 23, 27) туда не вписываются.
Варианты: (а) добавить пятую категорию `tibbiyot` («Tibbiyot / Медицина») и фильтр на странице; (б) отнести медицину к `aniq`; (в) к `gumanitar`.
**Рекомендация: (а).** Медицина — 4 направления, 4 вуза, у абитуриента это отдельный выбор; в (б) и (в) фильтр начнёт врать (подпись `gumanitar` сейчас «Iqtisodiyot», при 31 направлении там ещё педагогика, филология, право, медиа). Цена: одна строка в `Category`, миграция, одна кнопка и ключи `p2a_cat_*` в трёх JSON. Заодно переименовать подпись `gumanitar` в «Iqtisodiyot va gumanitar» и расширить `Direction.Icon` значениями, которые уже умеет рисовать `media.js` (business, math, chemistry, biology, history, geography, english).
Таблица category/icon для всех 31 направлений — в `docs/NOTION-SEED-CHECK.md`, п. 2.3.

### 2. Название направления 23
В заметках: узбекское «Кимё ва биотехнология» (химия и биотехнологии), английское «Chemistry & Chemical Engineering». Описание и профессии — про химию и химическую инженерию, а биотехнология (KIUT) отдельно в разделе II как №27.
Варианты: (а) оставить как в seed: uz «Kimyo va kimyoviy muhandislik», биотехнология отдельно (31 направление); (б) переименовать в «Kimyo va biotexnologiya» и слить 27 в 23 (30 направлений).
**Рекомендация: (а).** Английское название и описание согласованы между собой, в 23 только Webster Chemistry и NewUU Chemical and Materials Engineering; биотехнология в заметках отдельно перечислена как уникальное направление KIUT, значит узбекский заголовок скорее оговорка. Если хотите объединить, это правка двух записей и переноса одной программы.

### 3. INHA: склейка UK-факультетов
В заметках у INHA: «Korean programs» → SOCIE, SBL; «UK Program Faculties» → «Information Technology» (потом 3 специализации: AI, Cyber, Data) и «Business Management»; «Italy Program Faculties» → Computer Engineering (Data Science). В seed: 5 «факультетов», из них «UK Program — Information Technology» и «UK Program — Business Management» (второй содержит один трек с тем же названием).
Вариант (а): оставить. Вариант (б): один факультет «UK Program» с 5 треками (Information Technology (general) → 4, AI → 2, Data Engineering → 2, Cyber Security → 3, Business Management → 6) и «Italy Program»; всего 31 факультет вместо 32, программ по-прежнему 137.
**Рекомендация: (б).** Заметки называют «UK Program» группой, а IT и Business Management — её программами; названия «UK Program — …» придуманы при разборе, и дубль «факультет Business Management → трек Business Management» выглядит на сайте странно. Трек «Information Technology (general)» остаётся: заметки в разделе направлений №4 прямо называют «UK Program — Information Technology».

### 4. В7: привязка EntranceExam — РЕШЕНО (M2M, миграция 0007)
Сейчас: `EntranceExam.university_track` — обычный FK (один экзамен принадлежит одной программе), `SampleTest.entrance_exam` — FK (у экзамена несколько тестов), `ExamSubjectRule` — на экзамене. В моке JS цепочка та же: `entranceExam.university_track_id` → `sampleTest.entrance_exam_id`.
Проблема: экзамен вроде TIL общий для многих программ (у TTPU 12), поэтому по текущей схеме нужно 12 копий экзамена и 12 копий пробного теста со всеми вопросами; правка вопроса — в 12 местах. А вы хотите, чтобы один sample test мог принадлежать нескольким программам.
Варианты:
- **A. `EntranceExam.university_tracks` = ManyToMany на UniversityTrack** (SampleTest и правила остаются на экзамене). Один экзамен (и его тесты) → много программ; у программы может быть несколько экзаменов. Правок меньше всего.
- B. `UniversityTrack.entrance_exam` = FK на экзамен (много программ → один экзамен). Проще запросы, но у программы только один экзамен.
- C. Привязка к University (M2M). Грубее: внутри вуза у программ бывают разные тесты.
**Рекомендация: A.** Данных в БД ещё нет (таблиц нет в db.sqlite3), поэтому миграция безопасна. Что затрагивает: `related_name` `entrance_exams` у программы остаётся тем же; админка (`EntranceExamInline` у программы заменить на M2M-виджет, фильтры `entrance_exam__university_track__university` → `...university_tracks__university`), seed (поле `university_tracks` у TIL уже заготовлено). Модель не менял — жду подтверждения.
Отдельно: привязку TIL ко всем 12 программам TTPU я взял как предположение, в заметках её нет. Также название «TIL (Test in Laib)» похоже на опечатку (обычно TIL = Test In Laboratorio) — проверьте.

## Решения Amina от 2026-12-12 (внесено)
- **Категория `tibbiyot`** добавлена (`Direction.Category`, миграция 0008), фильтр «Tibbiyot» на странице направлений, ключ `p2a_cat_tibbiyot` в uz/ru/en; подпись `gumanitar` теперь «Iqtisodiyot va gumanitar». В `Direction.Icon` добавлены business, math, chemistry, biology, history, geography, english. Заметка: в моке `SQL_DB.directions` (4 направления) медицины нет, поэтому фильтр «Tibbiyot» пока пустой; заработает, когда страница будет брать направления из БД.
- **Направление 23** оставлено: «Химия и химическая инженерия».
- **INHA:** один факультет «UK Program» (5 программ) + «Italy Program»; всего 31 факультет.
- **В7:** M2M `EntranceExam.university_tracks` (миграция 0007).
- **Вопросы:** остаются 6 уникальных (в JS пул повторяется до 40).
- **Subject:** временно math (Matematika), english (Ingliz tili), fizika (Fizika), logika (Logika); без TrackSubject, материалов и Instruction. `ExamSubjectRule` не добавлялся: в JS правила дают 18+12+12 = 42 вопроса при 40.
- **NUU → NewUU** (ключ `NEWUU`, `short_name` NewUU, имя New Uzbekistan University).
- **Логотипы** 10 вузов: `static/images/universities/logos/<slug>.<ext>` (wiut, inha, webster, mdis, amity, bmu, newuu, cau, kiut, ttpu); в seed `University.logo = universities/logos/<файл>` (загрузчик копирует файл в media). WIUT, Webster и NewUU были светлыми под тёмный фон, для белой плашки перекрашены в синий; оригиналы в `logos/light/`.
- Скрипты: `core/seed/enrich_seed.py`, затем `core/seed/apply_decisions.py` (оба идемпотентны).
- **TIL:** название «TIL (Test in Laib)» верное (оставлено), TIL с его sample test привязан ко всем 12 программам TTPU.
- **KIUT «Construction and installation of utility lines»:** направление 14 (Civil & Transport Engineering) по смыслу — решено, в seed пометка у записи.
