# Проверка раскладки Notion → модели `core` (unigo-notion-by-models.json)

Дата: 2026-12-12. Ветка `claude` (PR #4). Модели, миграции и БД **не менялись**, данные не загружались.

Проверено: `unigo-notion-by-models.json` (31 Direction, 10 University, 32 Faculty, 137 UniversityTrack), `build_seed.py`, актуальные `core/models/*.py`, `core/translation.py`, миграции 0001–0006 (`makemigrations --check` → «No changes detected»), ранний черновик `core/seed/unigo-seed-draft.json` (тоже разбор Notion, но сделанный отдельно).

## 0. Источники сверки

Первая версия отчёта делалась без исходного текста (Notion-коннектор видит только стартовый шаблон). Затем Amina приложила `notion_unigo.txt`, и сверка выполнена по нему: заметки разобраны программно (списки вузов, заголовки и строки раздела FACULTIES, все строки раздела YO'NALISHLAR, раздел II) и сопоставлены с JSON. Дополнительно сверены `build_seed.py` (идентичен загруженному ранее) и черновик `core/seed/unigo-seed-draft.json`.

## 1. Что верно

| Проверка | Результат |
|---|---|
| Количество | 31 / 10 / 32 / 137 — совпадает с `build_seed.py` и с черновиком (31/10/32/137). Сумма по вузам: треков 47+13+12+12+11+11+10+8+7+6 = 137, факультетов 8+6+5+5+4+2+2 = 32. |
| `build_seed.py` ↔ JSON | Перезапуск скрипта даёт тот же набор: 137 треков, у каждого совпали (вуз, факультет, название, направление). |
| Черновик ↔ JSON | 136 из 137 треков совпали по (вуз, факультет, название, направление); 32 факультета совпали по порядку и названиям. Единственное отличие — исправление «Story (History)» → «History» (см. 3.6). |
| JSON ↔ `notion_unigo.txt`: программы | В заметках 135 строк-программ в FACULTIES; в JSON 137. Все 135 есть в JSON под тем же вузом (разница только в орфографии: «Story»→«History», «Business Adminstration»→«Business Administration», «Administration (BA)»→«Business Administration (BA)»; у NewUU название сохранено полностью вместе с «— Innovation and Entrepreneurship»). Лишние 2 записи — INHA «Information Technology (general)» и INHA «Business Management» (в заметках это заголовки, а не строки, см. 3.2). Пропусков и дублей нет, вуз каждой программы верен (по всем 10 вузам совпадает и число программ). |
| JSON ↔ заметки: направления | Для всех 137 программ программно проверено, что в разделе YO'NALISHLAR/II она стоит именно в назначенном направлении: расхождений 0. Единственная программа, которой нет ни в одном списке направлений, — KIUT «Construction and installation of utility lines». BMU «Business Administration (Project Management / Digital Marketing and E-Business)» в заметках сокращены, это те же программы. |
| JSON ↔ заметки: факультеты | Все 34 заголовка уровня «###» из FACULTIES отражены (кроме группового «Korean programs» у INHA, он не сохранён как факультет, что нормально); у каждой программы факультет совпадает с заголовком, под которым она стоит в заметках. У Westminster, Amity и BMU заголовков в заметках нет — `faculty=null` верно. Узбекские названия 3 факультетов NewUU взяты из скобок в заметках. |
| JSON ↔ заметки: описания | Описания 20 программ (Westminster 6, INHA 4, BMU 2, NewUU 8) и 3 факультетов INHA совпадают с заметками. QMU-диплом есть в заметках у BMU «Accounting and Finance» и «Banking and Finance» («+QMU»). Название, `desc` и `jobs` направлений 1–23 (uz) совпадают с кириллицей в заметках (транслитерация проверена программно), включая «(Дастурчи)» → «(Dasturchi)». |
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

## 3. Спорные места (проверено по тексту заметок)

### Пять спорных мест из задачи
1. **KIUT «Construction and installation of utility lines» → 14. Подтверждено частично.** В заметках это строка 6 факультета «Faculty of Architecture, Construction and Arts» — вуз и факультет верны. В разделе YO'NALISHLAR её нет: в №14 у KIUT только «Construction» (из этого же факультета), в №15 четыре других программы этого факультета. Прямого указания направления нет. Из имеющихся 14 подходит по смыслу (строительство и монтаж инженерных сетей); 15 и 11/26 хуже. Оставить 14, пометить как предположение и спросить Amina.
2. **INHA — раскладка соответствует заметкам, но нужны два косметических решения.**
   - В заметках: «1. Korean programs» (группа) → SOCIE (CSE, ICE), SBL («Administration (BA)», Logistics); «3. UK Program Faculties» → «Information Technology» (later 3 majors: AI, Cyber Security, Data Engineering) и «Business Management» (заголовок без подпунктов); «4. Italy Program Faculties» → «Computer Engineering (Data Science)». В разделе направлений №4 стоит «UK Program — Information Technology», №6 — «UK Program — Business Management», №2 — AI, Data Engineering и Italy Program, №3 — Cyber Security. То есть IT и Business Management в заметках — это программы группы «UK Program», а AI, Cyber, Data — специализации IT.
   - JSON это передаёт так: факультет «UK Program — Information Technology» (AI, Data Engineering, Cyber Security + синтетический трек «Information Technology (general)» → 4), факультет «UK Program — Business Management» (один трек «Business Management» → 6), факультет «Italy Program» (Computer Engineering (Data Science) → 2). Направления всех треков верны.
   - Замечания: (а) названия факультетов с префиксом «UK Program —» составлены при разборе; (б) «Business Management» оказывается и факультетом, и единственным треком внутри него (дубль названия); (в) «Information Technology (general)» — трек, которого в заметках нет как строки, он создан из заголовка. Более близкий к заметкам вариант (рекомендую, на выбор Amina): один факультет «UK Program» с 5 треками (Information Technology (general) → 4, Artificial Intelligence → 2, Data Engineering → 2, Cyber Security → 3, Business Management → 6) и факультет «Italy Program»; тогда факультетов 31, программ по-прежнему 137. Текущий вариант тоже допустим.
3. **NewUU «Industrial Management — Innovation and Entrepreneurship» → 12. Подтверждено заметками:** в разделе направлений №12 прямо перечислено «New Uzbekistan University: School of Management — Industrial Management — Innovation and Entrepreneurship». Расположение в School of Management верно. (Если смотреть по смыслу, может показаться, что это 6, но заметки говорят 12.)
4. **KIUT «Clothing design» → 15. Подтверждено заметками:** №15 перечисляет у KIUT «Architecture and Urban Planning, Interior Design, Clothing Design, Painting». Направление 30 «Fashion Industry» по разделу II — только MDIST «Fashion Product and Promotion».
5. **KIUT «International Economic Relations» → 7. Подтверждено заметками:** №7 перечисляет «KIUT: Faculty of Economics — International Economic Relations». «International Relations» того же факультета — №19 (тоже по заметкам).

### Webster и MDIST
- **Webster:** заголовки «Bachelor of Science/Arts/Education/Laws Degrees» (в JSON без слова «Degrees») — степени, не факультеты; все 11 программ стоят под правильными заголовками и в правильных направлениях. Оставить как есть или сделать `faculty=null` — на усмотрение Amina.
- **MDIST:** два заголовка — партнёрские вузы Sunderland (6 программ) и Teesside (7). Программы и направления верны. Оставить как факультеты (иначе потеряется группировка).

### Другие расхождения, найденные при сверке
6. **Направление 23: название в заметках не совпадает с английским.** В заметках узбекское название «Кимё ва биотехнология» (Chemistry **and biotechnology**), английское «Chemistry & Chemical Engineering». В JSON `name_uz` = «Kimyo va kimyoviy muhandislik», `name_ru` = «Химия и химическая инженерия» — то есть взят английский вариант, а узбекское название из заметок потеряно. Описание и профессии (химические процессы, материалы, инженер-химик) относятся к химии/хим. инженерии, и в направлении только Webster Chemistry и NewUU Chemical and Materials Engineering; биотехнология (KIUT) отдельно в №27. Рекомендуется оставить JSON как есть, но уточнить у Amina, не нужно ли название «Kimyo va biotexnologiya».
7. **Направление 4: `name_en` в JSON «IT & Hardware (Computer Engineering & IT)»,** в заметках «IT & Hardware» (скобка «Computer Engineering & IT» добавлена из русского/узбекского названия). Рекомендуется вернуть «IT & Hardware» либо оставить расширение сознательно.
8. **Тексты направлений:** название и `desc/jobs` uz совпадают с заметками. `ru` и `en` — перевод при разборе (в заметках только кириллица uz), нужна вычитка носителем. Для 24–31 в заметках есть только раздел II без описаний, названия `name_*` — составлены при разборе («Filologiya va tarjimashunoslik» ← «Филология и таржимашунослик» и т. д.) и совпадают по смыслу.
9. **Регистр и пунктуация названий KIUT не единообразны** (прямо в заметках: «Space technologies», «Mechanical engineering Technology», «Elevator engineering», «Philology and Language teaching ( Russian language)» vs «Philology and language teaching ( Japanese)»). В JSON пробелы в скобках убраны, регистр оставлен как в заметках (прежнее замечание про расхождение с `N` в `build_seed.py` — только в проверочной таблице, на данные не влияет). Привести к единому виду — по желанию.
10. **Опечатки в заметках:** KIUT «Story» → «History» (верно: раздел II «History, Physical Culture»); Amity «Business Adminstration» → «Business Administration» (исправлено); INHA SBL «Administration (BA)» → «Business Administration (BA)» (в разделе №6 написано «Business Administration (BA)»). Все три исправления обоснованы.
11. **Короткие названия вузов:** в заметках только сокращения/слова (WESTMINSTER, INHA UNIVERSITY in TASHKENT, MDIST, TURIN, New Uzbekistan University…). В JSON полные названия не восстановлены (пример: «Turin», «MDIST»), а фронт использует TTPU/WIUT/MDIS. Нужен явный словарь `ref → short_name/slug` (см. 2.4).

## 4. Порядок и способ загрузки (когда понадобится)

1. Direction (базовые `name`/`desc` заполнять через `name_uz`/`desc_uz`; ключ — `ref`).
2. DirectionJob (после п. 2.1).
3. University (+ `location_uz` обязателен).
4. Faculty (связь по `University.ref`; уникальность — (university, name), у NewUU базовое имя = uz).
5. UniversityTrack (связь по `ref` вуза, факультета, направления; `bachelor_years`, `bg_img` обязательны).

Грузить через ORM (`Model.objects.create(name_uz=..., ...)`), а не сырым SQL: modeltranslation сам заполняет базовые поля из `*_uz`. Идемпотентность: ключи (University.ref), (university, name_en) для Faculty, (university, faculty, track_name_en) для UniversityTrack.

## 5. Итог: что исправить в JSON/скрипте

1. Direction: убрать `jobs_*` → новый раздел `DirectionJob` (2.1).
2. UniversityTrack: убрать `statistics_*`, `achievements_*` (QMU — в `desc` двух BMU-треков) (2.2).
3. Direction: `frontend_hint` заменить на реальные `category`/`icon` из choices (или расширить `Direction.Icon` и решить с категорией для медицины) (2.3).
4. University: заполнить `location_uz` (обязательно), добавить `short_name`; обновить `_readme.required_but_missing` (logo/bg уже необязательны) (2.4).
5. UniversityTrack: определить `bachelor_years` и `bg_img` до загрузки (2.5).
6. Решить по заметкам: KIUT Utility lines → 14 (в заметках направление не указано, оставить 14 и подтвердить); INHA — по желанию объединить два UK-факультета в один «UK Program» (раздел 3, п. 2). Остальные 4 спорных места заметками подтверждены.
7. Направление 23: сверить название (в заметках uz «Кимё ва биотехнология»); направление 4: вернуть `name_en` «IT & Hardware» (пп. 3.6–3.7).
8. Вычитать ru/en переводы направлений; единообразить регистр названий KIUT (по желанию).
