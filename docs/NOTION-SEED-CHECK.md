# Проверка раскладки Notion → модели `core` (unigo-notion-by-models.json)

Дата: 2026-12-12. Ветка `claude` (PR #4). Модели, миграции и БД **не менялись**, данные не загружались.

Проверено: `unigo-notion-by-models.json` (31 Direction, 10 University, 32 Faculty, 137 UniversityTrack), `build_seed.py`, актуальные `core/models/*.py`, `core/translation.py`, миграции 0001–0006 (`makemigrations --check` → «No changes detected»), ранний черновик `core/seed/unigo-seed-draft.json` (тоже разбор Notion, но сделанный отдельно).

## 0. Главное ограничение: сверка с самим Notion не выполнена

Notion-коннектор подключён, но в доступном workspace есть только стартовый шаблон («Getting Started», «To Do List»). Поиск по `Unigo`, `INHA`, `KIUT`, `Westminster`, `Webster`, `FACULTIES`, `YO'NALISHLAR` ничего не нашёл. Исходного `notion_unigo.txt` в проекте тоже нет. Поэтому:

- сверка «JSON ↔ текст заметок» **не сделана**; вместо неё сверено «JSON ↔ build_seed.py ↔ черновик unigo-seed-draft.json». Черновик — отдельный ранний разбор тех же заметок;
- чтобы закрыть этот пункт, нужен текст заметок: либо открыть доступ коннектора к странице, либо положить `notion_unigo.txt` в `/mnt/project-files/`. Остальное в отчёте от Notion не зависит.

## 1. Что верно

| Проверка | Результат |
|---|---|
| Количество | 31 / 10 / 32 / 137 — совпадает с `build_seed.py` и с черновиком (31/10/32/137). Сумма по вузам: треков 47+13+12+12+11+11+10+8+7+6 = 137, факультетов 8+6+5+5+4+2+2 = 32. |
| `build_seed.py` ↔ JSON | Перезапуск скрипта даёт тот же набор: 137 треков, у каждого совпали (вуз, факультет, название, направление). |
| Черновик ↔ JSON | 136 из 137 треков совпали по (вуз, факультет, название, направление); 32 факультета совпали по порядку и названиям. Единственное отличие — исправление «Story (History)» → «History» (см. 3.6). |
| Ключи связей | Все `Faculty.university`, `UniversityTrack.university/faculty/direction` указывают на существующие `ref`. Факультет трека всегда принадлежит вузу этого трека. `ref` треков уникальны (137). Пустых факультетов нет, направлений без треков нет, дублей (вуз, название) нет. |
| 21 трек без факультета | Westminster 7 + Amity 6 + BMU 8 = 21. Модель допускает (`faculty` null=True, SET_NULL). 116 треков с факультетом. |
| Длины полей | Максимум: `track_name` 80, имя факультета 54, элемент `jobs` 95, все ≤ 255. `Direction.desc` и остальные `desc` — TextField. |
| Кол-во профессий | В 23 направлениях число элементов `jobs` одинаково в uz/ru/en (в запятых внутри скобок нет), можно делить по `, ` и пары собираются по индексу. |
| uz-тексты | Латиница в `desc_uz`/`jobs_uz` сверена с кириллицей из черновика автоматической транслитерацией: расхождений по смыслу нет. |
| Имена полей | `Faculty` и `University` (кроме `location`) — ключи совпадают с полями модели и колонками modeltranslation. |
| Порядок загрузки | Direction → University → Faculty → UniversityTrack корректен, но нужно вставить DirectionJob после Direction (см. 2.1). |

## 2. Что не соответствует моделям (после аудита и миграций 0004–0006)

### 2.1 Direction.jobs → DirectionJob (ломается загрузка)
- В JSON у Direction есть `jobs_uz/jobs_ru/jobs_en` — одна строка через запятую. В модели Direction такого поля нет, профессии — отдельная модель `DirectionJob(direction FK, name [uz/ru/en], order)`.
- Исправить: убрать `jobs_*` из Direction, добавить в JSON раздел `DirectionJob`: для каждого из 23 направлений разделить `jobs_xx` по `, ` и по индексу собрать записи `{direction: ref, order: i, name_uz, name_ru, name_en}` (≈ 70–80 записей). У направлений 24–31 профессий в Notion нет — записей не будет.
- Загружать после Direction.

### 2.2 UniversityTrack.statistics и achievements (полей больше нет)
- `statistics_uz/ru/en` (137 записей, все null) и `achievements_uz/ru/en` (2 записи) — в модели нет. Это решение аудита; `unknown keys` при проверке по `apps.get_model`: именно эти 6 ключей.
- statistics: просто удалить из JSON.
- achievements — единственное содержательное: BMU «Accounting and Finance» и «Banking and Finance», фраза про диплом Queen Margaret University (QMU). Предлагаю дописать эту фразу в конец `desc` этих двух треков (во все три языка) и удалить ключи. Если не нужен — удалить.

### 2.3 Direction.category и Direction.icon (frontend_hint не подходит к choices)
- В моделях `category` ∈ {texnik, aniq, sanat, gumanitar}, `icon` ∈ {engineering, architecture, it, finance, medicine, law, languages}. В JSON лежит `frontend_hint` с другими значениями: category `it/business/engineering/arts/medicine/humanities/science`, icon ещё `business/geography/english/math/chemistry/biology/history`. Ни одно из category-значений не входит в choices (кроме, возможно, совпадений по слову), и 7 icon-значений (business, geography, english, math, chemistry, biology, history) тоже не входят. `full_clean()`/админка такие записи отклонят; в БД запись создастся (проверки choices на уровне БД нет), но данные будут «грязные».
- Иконки `business, math, chemistry, biology, history, geography, english, physics` есть в `static/js/media.js`, то есть фронт их умеет рисовать. Значит правильнее **добавить эти значения в `Direction.Icon`** (миграция), а не терять их. Это правка модели — решает Amina.
- Категория — на фронте 4 фильтра (`directions.html`: Texnik, Aniq fanlar (IT), San'at va Arxitektura, Iqtisodiyot), а `gumanitar` подписан «Iqtisodiyot». Медицина (16, 17, 18, 28) и «чистая наука» (22, 23, 27) в 4 категорию не ложатся. Нужно решение: либо добавить категорию (напр. `tibbiyot`), либо отнести медицину к `aniq`/`gumanitar`.
- Предлагаемое соответствие (если решить так: добавить в Icon недостающие значения, а категории оставить 4 + `tibbiyot`):

| Направления | category | icon |
|---|---|---|
| 1, 2, 3, 4 | aniq | it |
| 5, 6, 9, 10 | gumanitar | business |
| 7, 8 | gumanitar | finance |
| 11, 12, 13, 14, 26 | texnik | engineering |
| 25 | texnik | medicine |
| 15, 30 | sanat | architecture |
| 16, 17, 18, 28 | tibbiyot (или решение Амины) | medicine |
| 19 | gumanitar | law |
| 20 | gumanitar | geography |
| 21 | gumanitar | english |
| 22 | aniq | math |
| 23 | aniq | chemistry |
| 24, 29 | gumanitar | languages |
| 27 | aniq | biology |
| 31 | gumanitar | history |


### 2.4 University.location обязателен, а в JSON везде null
- `University.location` — CharField без null (переводимое поле: нужен минимум `location_uz`, т.к. базовая колонка берётся из дефолтного языка). В JSON все 10 `location_*` = null → создание упадёт на NOT NULL. Заполнить до загрузки (город/адрес) либо временно поставить заглушку «Toshkent». Из заметок взять нельзя — их там нет.
- `University.logo` и `bg` в моделях **больше не обязательны** (`null=True` после аудита). В `_readme.required_but_missing` (и в вашем резюме) они указаны как обязательные — это устарело, из списка убрать.
- Поля модели, которых нет в JSON (все необязательные): `short_name`, `country`, `students_count`. `short_name` лучше задать сразу: фронт уже использует сокращения (media.js: TTPU, INHA, TATU, WIUT, MDIS, WEBSTER, AMITY), а в JSON имена вузов — «Westminster», «Turin», «MDIST», «CAU», «KIUT», «BMU» без расшифровки. Заметьте: `ref` `MDIST` vs slug `mdis` в media.js, `TURIN` vs `ttpu`, `WESTMINSTER` vs `wiut` — расхождение ключей; при загрузке нужен явный словарь соответствия.

### 2.5 UniversityTrack: обязательные поля пустые
- `bachelor_years` (PositiveSmallIntegerField, без null) и `bg_img` (ImageField, без null и blank) — в JSON у всех 137 null. Без значений create не пройдёт. Предложение: `bachelor_years` = 4 как значение по умолчанию на время загрузки (но это выдумка, не из Notion — пометить), `bg_img` — файл-заглушка. Решение по `bg_img` уже принято Аминой (оставить обязательным, фон программы берёт front).
- `foundation_years` — необязательное, null допустим.

### 2.6 Direction: поле short_desc и обязательность
- `short_desc` (слоган, ≤255) в JSON нет — необязательное, пропустить можно.
- `logo` и `bg_img` у Direction: `null=True`, в JSON null — допустимо. В `_readme.required_but_missing.Direction: []` верно.
- Направления 24–31 без `desc`: допустимо (null).

## 3. Что в раскладке сомнительно или нужно подтвердить

Сверка с текстом заметок не сделана (см. раздел 0), поэтому эти пункты — по логике и по внутренней согласованности.

1. **KIUT «Construction and installation of utility lines» → направление 14.** Нет ни в одном списке направлений в заметках (по `build_seed.py` это единственный «unlisted» трек), направление назначено по аналогии. По смыслу (прокладка и монтаж инженерных сетей — это строительство) 14 «Civil & Transport Engineering» подходит лучше любого другого; 11 и 26 хуже. Оставить 14, но попросить Amina подтвердить по заметкам. Расположение: факультет «Faculty of Architecture, Construction and Arts», вуз KIUT — верно.
2. **KIUT «Clothing design» → 15** (а не 30 «Fashion Industry»). Описание направления 15 («interyer va liboslar dizayni») прямо упоминает одежду, и в заметках, судя по `build_seed.py`, «Clothing design» входит в №15. Но получается, что направление 30 «Moda sanoati» содержит только MDIST «Fashion Product and Promotion». Это нормально, но проверьте, что в заметках «Fashion» не относится к 30 и для KIUT.
3. **KIUT «International Economic Relations» → 7 (Economics)**, а не 19 (International Relations & Law). Стоит в заметках в №7, на это указывает `build_seed.py`; если по смыслу в заметках раздела «Yo'nalishlar» этого нет — проверить.
4. **NUU «Industrial Management — Innovation and Entrepreneurship» → 12** (Industrial & Manufacturing Engineering), хотя стоит в School of Management. По `build_seed.py` №12 так и записано; но по смыслу может быть 6 (Business Administration & Management). Проверить в заметках.
5. **INHA** (5 «факультетов»: SOCIE, SBL, UK Program — Information Technology, UK Program — Business Management, Italy Program). Раскладка внутренне согласована: SOCIE → CSE (1), ICE (4); SBL → BA (6), Logistics (10); UK IT → AI (2), Data Engineering (2), Cyber Security (3), IT (general) (4); UK BM → Business Management (6); Italy → Computer Engineering (Data Science) (2). Замечания:
   - Названия «UK Program — Information Technology» и «UK Program — Business Management» могут быть составными, придуманными при разборе (по комментарию в `build_seed.py` заголовок в Notion — «UK Program — Information Technology»; для Business Management это не подтверждено). Нужно сверить точные заголовки.
   - Трек «Information Technology (general)» (4) добавлен при разборе (по комментарию в `build_seed.py`, в списке программ INHA такой строки нет) (есть только упоминание в «Yo'nalishlar» №4: «UK Program — Information Technology»). Это синтетическая запись, не настоящая программа. Рекомендую либо убрать, а факультет оставить, либо подтвердить, что это отдельная программа.
   - INHA имеет 6 направлений на 10 треков, а `Information Technology` из N (направление 4) сопоставлен через ALIAS к synthetic-треку — именно поэтому «PROBLEMS 0».
6. **KIUT «Story» → «History»**: в черновике было «Story (History)», в JSON «History». Правка разумная (опечатка, в разделе II «History»), но из этого видно, что оригинал в Notion — «Story (History)», проверить.
7. **Webster**: заголовки Bachelor of Science/Arts/Education/Laws сделаны факультетами. Это степени, а не факультеты; на сайте в списке факультетов вуза будут «Bachelor of Education» и «Bachelor of Laws» по 1 программе. Вариант: оставить (сохраняется группировка) или сделать `faculty=null`, а степень вынести в `desc` трека. Решение за Amina; по умолчанию — оставить как есть.
8. **MDIST**: 2 «факультета» — это партнёрские вузы (Sunderland, Teesside), 6 + 7 программ. Расположение программ внутренне согласовано (Fashion Product and Promotion → 30; Airline and Airport Management → 20; Graphic Design & International Marketing → 9; Business Economics → 7; Finance, Investment and Banking → 8; HR/Project Management/International Business → 6).
9. **Tourism-направление 20 у Amity/CAU/KIUT/MDIST** — расположение верно; **Aviation Engineering (TURIN) → 13**, **Space technologies (KIUT) → 13**.
10. Регистр названий KIUT непоследователен: «Mechanical engineering Technology», «Space technologies», «Elevator engineering», «Preschool education», «Philology and Language teaching (Russian language)» vs «Philology and language teaching (Japanese)», «Translation Studies (Chinese, English)». В `N` внутри `build_seed.py` те же названия записаны иначе («Mechanical Engineering Technology», «Space Technologies», «Elevator Engineering»), они сравниваются без регистра, поэтому расхождение не видно. Единообразить регистр (Title Case) перед загрузкой.
11. **Переводы направлений**: в Notion есть только узбекская кириллица (черновик). `name_*` и `desc_ru/en`, `jobs_ru/en` — переводы Claude при разборе, их нужно вычитать. Особенно: `name_uz` направления 5 «Biznes va IT uyg'unligi» не совпадает по смыслу с `name_en` «Business & Management Information Systems» (в ru «Бизнес и информационные системы управления» ближе к en); в `jobs_uz` направления 1 добавлено «(Dasturchi)», в черновике этого нет; в `jobs_ru` направления 1 — «(разработчик)».
12. **Переводы факультетов и треков**: `_uz/_ru/_en` у всех одинаковые (английские имена собственные), кроме 3 факультетов NUU с узбекским названием. Это согласуется с `translation.py` (name/desc переводимые) — fallback uz→ru→en в любом случае вернёт английское имя. Для NUU ru-названия факультетов копируют английские (в ru тоже можно оставить).

## 4. Порядок и способ загрузки (когда понадобится)

1. Direction (базовые `name`/`desc` заполнять через `name_uz`/`desc_uz`; ключ — `ref`).
2. DirectionJob (после п. 2.1).
3. University (+ `location_uz` обязателен).
4. Faculty (связь по `University.ref`; уникальность — (university, name), у NUU базовое имя = uz).
5. UniversityTrack (связь по `ref` вуза, факультета, направления; `bachelor_years`, `bg_img` обязательны).

Грузить через ORM (`Model.objects.create(name_uz=..., ...)`), а не сырым SQL: modeltranslation сам заполняет базовые поля из `*_uz`. Идемпотентность: ключи (University.ref), (university, name_en) для Faculty, (university, faculty, track_name_en) для UniversityTrack.

## 5. Итог: что исправить в JSON/скрипте

1. Direction: убрать `jobs_*` → новый раздел `DirectionJob` (2.1).
2. UniversityTrack: убрать `statistics_*`, `achievements_*` (QMU — в `desc` двух BMU-треков) (2.2).
3. Direction: `frontend_hint` заменить на реальные `category`/`icon` из choices (или расширить `Direction.Icon` и решить с категорией для медицины) (2.3).
4. University: заполнить `location_uz` (обязательно), добавить `short_name`; обновить `_readme.required_but_missing` (logo/bg уже необязательны) (2.4).
5. UniversityTrack: определить `bachelor_years` и `bg_img` до загрузки (2.5).
6. Подтвердить по заметкам: KIUT Utility lines (14), INHA заголовки и синтетический трек IT (general), NUU Industrial Management (12), KIUT «Story», Clothing design, International Economic Relations (раздел 3).
7. Единообразить регистр названий KIUT и вычитать ru/en переводы направлений (3.10–3.11).
