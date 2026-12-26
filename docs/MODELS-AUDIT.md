# Аудит Django models ↔ frontend (pages)

Только анализ: код моделей, миграций, `translation.py` и админки **не менялся**.
Сверка: `core/models/*.py`, `core/translation.py`, `core/admin/*.py`, `docs/MODELS.md` с шаблонами `templates/qabul_uz_full_multipage_site/*.html`, `static/js/app.js` (`SQL_DB`), `static/js/media.js`, `static/data/sample-exam.json`.

Важно: страницы пока берут данные из JS-моков (`SQL_DB` в `app.js` и массивы `PROGRAMS`, `UNI_PAGE`, `UNI_PROGRAMS`, `PROG_UNIS` в шаблонах), а не из БД. Поэтому «что показывает фронт» = то, что есть в этих моках и в разметке. `static/js/page3.js` нигде не подключён и в сверке не участвует.

Обозначения: **Убрать** — поля нет на фронте. **Добавить** — есть на фронте, нет в модели. **Исправить** — тип, связь, обязательность или переводимость не подходят.

---

## Сводка (приоритетные пункты)

| # | Модель.поле | Решение |
|---|---|---|
| 1 | `Direction.jobs` | Убрать, сделать модель `DirectionJob` с FK на **Direction** (см. вопрос В1) |
| 2 | `UniversityTrack.statistics`, `UniversityTrack.achievements` | Убрать (модель, `translation.py`, админка) |
| 3 | `Direction`: нет `short`, `category`, `employment_rate`, иконки | Добавить |
| 4 | `University`: нет короткого названия (`TTPU`) и числа студентов | Добавить `short_name`, `students_count` |
| 5 | `TrackSubject`: нет `goal_chip` | Добавить (переводимое) |
| 6 | `Subject`: нет иконки и цветов | Добавить `icon`, `color`, `bg_color` |
| 7 | `Instruction`: у шага на фронте заголовок и описание, в модели одно `text` | Добавить `title`, `text` → описание |
| 8 | `TopicMaterial`: нет `video_meta`, `video_desc`, `pdf_desc`; `language` без choices | Добавить / исправить |
| 9 | `Analiz_Steps.answer` (FK на ответ) | Исправить: FK на **вопрос**; добавить `math` |
| 10 | `SampleQuestion`: нет `topic`; нет порядка вариантов | Добавить |
| 11 | `UniversityTrack.bg_img` обязательное, но не используется | Сделать необязательным или убрать |

---

## 1. Direction (`direction`)

Что показывают страницы:
- `directions.html`: название, короткий слоган (`short`), категория для фильтра-чипов, иконка, число вузов, % трудоустройства.
- `direction-detail.html` (hero): название, описание (`description`), список «профессий» вместо тегов, счётчики «3 вуза / 5 программ», фон, список программ.

| Поле | Проблема | Предложение |
|---|---|---|
| `jobs` (CharField 255, 🌐) | Строка через запятую, нельзя нормально вывести плашками, переводить, сортировать | **Убрать.** Новая модель `DirectionJob` (ниже). Из `translation.py` убрать `jobs`, из `DirectionAdmin` убрать `jobs` из `fieldsets` и `search_fields`, заменить на inline |
| `desc` (CharField 255, 🌐) | На фронте **два** текста: слоган на списке (`short`, ~40 символов) и описание в hero (`description`, ~150 символов). В модели одно поле, и оно на 255 символов | **Добавить** `short_desc` (CharField 255, 🌐, слоган для списка). `desc` сделать TextField, чтобы не упираться в 255 |
| `employment_rate` (закомментировано) | Нужно: `directions.html` рисует шкалу и «58%» | **Вернуть**: `PositiveSmallIntegerField` 0–100 (валидаторы), необязательное. Сейчас `DecimalField(5,2)` в комментарии избыточен |
| `general_achievements` (закомментировано) | Нигде не отображается (был только в моке и в неподключённом `page3.js`) | **Не возвращать**, удалить закомментированные строки |
| `category` (нет) | Чипы фильтра на `directions.html`: `texnik / aniq / sanat / gumanitar` | **Добавить** `category` — CharField с `choices` (или отдельная модель, если категории будут редактироваться) |
| иконка (`icon_type`, `icon_color`, `icon_bg`) | `media.js` рисует SVG-плитку по ключу (`it`, `engineering`, `architecture`, `finance`, …). В модели есть `logo` (ImageField), но фронт им не пользуется | Решить: **Добавить** `icon` (CharField choices = ключи из `media.js`), цвета брать из CSS; либо отказаться от SVG и показывать `logo`. Вопрос В3 |
| `logo`, `bg_img` | `bg_img`: hero сейчас берёт фото по ключу иконки (`DIR_PHOTO` в `media.js`), а не из модели | Оставить; на странице использовать `direction.bg_img` с запасным статичным фото |
| `uni_count`, `program_count` | Есть в моке, в модель добавлять **не надо**: считаются (`Count("tracks__university", distinct=True)`, `Count("tracks")`) | Аннотации в queryset, не поля |

### Новая модель `DirectionJob`

```
DirectionJob
  direction  FK → Direction, on_delete=CASCADE, related_name="jobs"
  name       CharField(255), 🌐 (названия профессий: Software Engineer, AI Engineer …)
  order      PositiveSmallIntegerField, default 0
Meta: ordering ("direction", "order", "id"); db_table "direction_job"
```

Название поля `related_name="jobs"` сохранит привычное `direction.jobs.all()`.

**Куда ставить:** в hero `direction-detail.html` (блок `<div style="display:flex; flex-wrap:wrap; gap:10px;">` под `#dirHeroDesc`) три плашки с `data-i18n="p3_tag_tech|p3_tag_innovation|p3_tag_ai"` («Technology», «Innovation», «AI & Security») заменяются на цикл по `direction.jobs`. Ключи `p3_tag_*` после замены можно удалить из `static/i18n/{uz,ru,en}.json` (тест `core` проверяет паритет, поэтому удалять сразу из всех трёх).

**Вопрос В1: к чему FK?** Пользователь написал «связывать с university по fk». По странице (скриншот `direction-detail`) профессии показываются в hero **направления**, и у университета на фронте профессий нет. Поэтому в аудите FK → **Direction**. Подтвердите, что имелось в виду именно это.

---

## 2. University (`university`)

Что показывают страницы: `universities.html` (карточка: бейдж/логотип, название, страна, описание, число факультетов и направлений, ссылка на сайт), `university-detail.html` (hero: логотип, **короткое название** `TTPU`, полное название, описание, локация, телефон, сайт, «программ» и «студентов», фон), `track-detail.html` (то же короткое/полное название, локация, телефон, сайт).

| Поле | Проблема | Предложение |
|---|---|---|
| `name` (🌐) | На фронте два названия: короткое (`TTPU`, `INHA`, `AMITY` — на чипах, в кругах-логотипах, поиске) и полное (`Turin Politexnika Universiteti (Toshkent)`, разное на uz/ru/en). В модели одно | Оставить `name` как **полное** (🌐). **Добавить** `short_name` (CharField 50, не переводится) |
| `students_count` (нет) | В hero «1 200 студентов». Сейчас значение помечено в коде как плейсхолдер | **Добавить** `PositiveIntegerField`, необязательное. Если цифры нет, блок скрывать |
| `location` (🌐) | Фронт использует «Узбекистан / Италия» (детальная), а на карточках `universities.html` отдельно **страна** (по ней же идёт поиск) | Вопрос В2: нужна ли отдельная `country` (🌐) для карточек и поиска, или хватит `location`. Рекомендация: добавить `country` |
| `logo`, `bg` (ImageField, **обязательные**) | Фронт показывает круг с текстом, если логотипа нет; `media.js` держит запасные файлы. Обязательность мешает завести вуз без картинок | **Исправить**: `null=True, blank=True` у обоих |
| `phone` | Фронт показывает и `tel:+998712030777`, и подпись `+998 (71) 203-07-77` | Одно поле достаточно: подпись форматировать кодом. **Не добавлять** `phone_label` |
| `website_url` | Подпись (`polito.uz`) выводится из URL | Одного поля достаточно |
| `badge_text`, `badge_bg` (в `SQL_DB`) | Нужны только для круга-заглушки без логотипа | Не добавлять: заглушка строится из `short_name` |
| `faculties_count`, `directions_count` | Считаются | Аннотации, не поля |
| Faculty | На страницах университета факультеты не выводятся, только счётчик на карточке | Модель оставить (уже добавлена), но учесть, что на фронте она пока нужна только для числа |

---

## 3. UniversityTrack (`university_track`)

Что показывают страницы: `track-detail.html` — название университета, направление, «Italian track», годы `1+3`, описание, список предметов; `direction-detail.html` и `university-detail.html` — название программы, описание, годы, университет, направление, строка про экзамен.

| Поле | Проблема | Предложение |
|---|---|---|
| `statistics` (TextField, 🌐) | **Нигде не отображается.** В моке был `{applicants, seats}`, в модель попало текстовым полем | **Убрать** (модель, `translation.py`, `UniversityTrackAdmin.fieldsets` «Описание и показатели»). Миграция удалит и колонки `statistics_uz/_ru/_en` |
| `achievements` (TextField, 🌐) | **Нигде не отображается** (тот же мок, плюс закомментированная строка в `page3.js`) | **Убрать** так же |
| `bg_img` (ImageField, **обязательное**) | `track-detail.html` берёт фон **университета** (`UG_MEDIA.trackBg('ttpu')` = фон вуза). Своего фона у программы на фронте нет | **Исправить**: сделать необязательным (`null=True, blank=True`) с запасным вариантом `university.bg`, или убрать совсем. Вопрос В4 |
| `track_name` (🌐) | Фронт показывает как название программы («Kompyuter injiniringi») — совпадает | Без изменений |
| «Italian track» | В заголовке `track-detail`, в хлебных крошках `subject-materials` и `exam-instructions` зашито `Italian track`, а в `track_name` лежит название программы. Короткой метки трека в модели нет | Вопрос В5: брать из `track_name` или добавить `label`/`short_name` (🌐) |
| `foundation_years`, `bachelor_years` | Соответствуют (`1+3`, `4`). Но `foundation_years=0` и `NULL` на фронте равнозначны (оба «без foundation») | Выбрать одно: `null=True` оставить, а в сид писать `NULL`, не `0` |
| `faculty` | Не используется на этих страницах | Оставить |
| `tags` (`SQL_DB.universityTracks`) | Нигде не рендерится | Не добавлять |
| `exam` (строка «TIL (Matematika, Fizika, Logika)» на `university-detail`) | Это производное: `EntranceExam.name` + список предметов `ExamSubjectRule` | Не добавлять поле; собирать из связанного экзамена |

---

## 4. Subject / TrackSubject

### Subject (`subject`)
| Поле | Проблема | Предложение |
|---|---|---|
| `icon`, `color`, `bg` (нет) | `track-detail.html` рисует плитку предмета `UG_MEDIA.tile(subj.icon, subj.color)` (`calc`, `atom`, `lang`, `brain`) | **Добавить** `icon` (CharField choices) и `color` (CharField 7, HEX); фон плитки можно считать из `color` |

### TrackSubject (`track_subject`)
| Поле | Проблема | Предложение |
|---|---|---|
| `goal_chip` (нет) | В строке предмета бейдж «Цель: B2 Reading» / «Termodinamika». В модели есть только `target_level` | **Добавить** `goal_chip` (CharField 100, 🌐) и внести в `translation.py` и админку |
| `target_level` (TextField, 🌐) | Короткая строка «A1 → B2» | Заменить на `CharField(255)`, TextField избыточен |
| `avg_completion_time` (CharField 100, 🌐) | Соответствует («~ 3 oy»). Строка свободная | Оставить; либо `PositiveSmallIntegerField` (месяцы) + форматирование через i18n, чтобы не переводить вручную |
| Порядок | Предметы идут в заданном порядке | **Добавить** `order` (PositiveSmallIntegerField) |
| Уникальность | Нет `UniqueConstraint(university_track, subject)`; можно задвоить предмет | **Добавить** ограничение |

---

## 5. TopicMaterial / Instruction (страницы `subject-language`, `subject-materials`)

### TopicMaterial (`topic_material`)
Страница показывает материалы **на выбранном языке** (uz/ru/en): видео (ссылка, «42 video», описание), PDF (ссылка, «12 MB • PDF», описание), шаги.

| Поле | Проблема | Предложение |
|---|---|---|
| `language` (CharField 50) | Свободный текст, а фронт работает ровно с `uz/ru/en` | **Исправить**: `choices` (`uz`, `ru`, `en`) и `UniqueConstraint(subject, language)` |
| `video_meta` («42 video») | Нет | **Добавить** `video_count` (PositiveSmallIntegerField), а подпись собирать через i18n |
| `video_desc` | Нет | **Добавить** `video_desc` (TextField). Не переводимое: материал уже языковой |
| `pdf_desc` | Нет | **Добавить** `pdf_desc` (TextField), тоже без перевода |
| `pdf_meta` («12 MB • PDF») | Нет | Не добавлять: размер берётся из `book_pdf.size` |
| `book_pdf` (FileField) | В моке это внешняя ссылка, в модели загружаемый файл | Принять решение: файл или URL. Если ссылки бывают внешними, **добавить** `book_url` |
| Привязка к программе | Фронт показывает один и тот же набор для предмета; в моке `topicMaterials[1]` игнорирует программу | Без изменений, если материал общий для предмета. Иначе нужен FK на `TrackSubject`. Вопрос В6 |

### Instruction (`instructions`)
| Поле | Проблема | Предложение |
|---|---|---|
| `text` (CharField 255, 🌐) | Шаг на фронте = `title` («Reja bilan tanishing») + `desc` (предложение). В модели один текст | **Добавить** `title` (CharField 255), `text` переименовать в `desc` (TextField) |
| 🌐 у `Instruction.text` | Инструкция принадлежит `TopicMaterial`, у которого уже есть `language`. Перевод через modeltranslation дублирует этот механизм и создаёт 3 колонки на каждый язык материала | **Убрать из `translation.py`** (`Instruction`) |
| `num` | Нужен для порядка; сейчас необязательный | Сделать обязательным (default 0) |

---

## 6. EntranceExam / ExamSubjectRule (страница `exam-instructions`)

| Поле | Проблема | Предложение |
|---|---|---|
| `warning` («Не отмечайте наугад…») | Есть в моке `SQL_DB.entranceExam.warning`, выводится на `exam-instructions.html`. В модели нет | Не добавлять поле: фраза выводится из `penalty_points` ключом i18n (`{n}` = штраф). Убрать `warning` из мока |
| `duration_minutes`, `total_questions` (нет) | `exam-instructions` и `exam-format` берут из `static/data/sample-exam.json` → `config.duration_minutes: 90`, `total_questions: 40` | **Добавить** в `EntranceExam` (или `SampleTest`): `duration_minutes` (PositiveSmallIntegerField), `total_questions` |
| `correct_points`, `penalty_points`, `skip_points` | Те же значения продублированы в `sample-exam.json` (`points_correct: 1`, `points_wrong: 0.25`) | Источник правды: модель. JSON-config после перехода на БД убрать. Сейчас два источника |
| `name` («TIL (Test in Laib)») | Свой экзамен для каждой программы: у двух программ TTPU один TIL, придётся дублировать запись | Вопрос В7: оставить FK на `UniversityTrack` или сделать связь с `University`/M2M |
| `ExamSubjectRule` | Совпадает с `rules` в моке (`subject_name`, `questions_count`). Мок хранит название предмета в самом правиле («Logika va Reading») | Название брать из `Subject.name`, отдельное поле не нужно |

---

## 7. SampleTest / SampleQuestion / SampleAnswer / Analiz_Steps (страницы `exam-format`, `result`)

Формат фронта (`sample-exam.json`): вопрос = `text`, необязательная картинка, `topic`, 4–5 вариантов, индекс правильного, `why` для каждого **неверного** варианта, `steps` (разбор) = список `{text, math}`.

| Модель.поле | Проблема | Предложение |
|---|---|---|
| `SampleQuestion.topic` (нет) | `result.html` строит разбивку по темам (Algebra, Functions, Geometry, Logarithms, Trigonometry, Others) с иконкой и названием на uz/ru/en | **Добавить** модель `QuestionTopic` (`name` 🌐, `icon`) и FK `SampleQuestion.topic` (SET_NULL), либо CharField choices |
| `SampleAnswer` — порядок | Варианты показываются как (a)–(e) по индексу, поля порядка нет, порядок зависит от `id` | **Добавить** `order` (PositiveSmallIntegerField) |
| `SampleAnswer.analiz` (CharField 255, **обязательное**, 🌐) | Для правильного варианта объяснения нет (`why[correct] = null`), для неверных текст с формулами TeX | **Исправить**: `null=True, blank=True`, `TextField` вместо 255 символов |
| `SampleAnswer.img` | У вариантов в JSON картинок нет (картинка только у вопроса) | Не используется. Оставить, если планируются картинки в вариантах, иначе убрать |
| `Analiz_Steps.answer` (FK → SampleAnswer) | Шаги решения относятся к **вопросу** (одно решение на вопрос), а не к конкретному варианту | **Исправить**: FK на `SampleQuestion` (`related_name="steps"`); `analiz_steps` у ответа убрать. Вопрос В8: нужны ли шаги для каждого варианта отдельно |
| `Analiz_Steps.math` (нет) | У шага есть формула отдельным блоком (`{text, math}`), которая рендерится KaTeX | **Добавить** `math` (TextField, необязательное, не переводится) |
| `Analiz_Steps.text` (CharField 255) | Шаги бывают длиннее, и в тексте есть `$…$` формулы | **Исправить**: `TextField` |
| `Analiz_Steps.img` | `ImageField` без `upload_to` (сохраняется в корень `MEDIA_ROOT`); на фронте не используется | Либо задать `upload_to`, либо убрать |
| `SampleTest.title`, `desc` (🌐) | На фронте не выводятся: заголовок экзамена статичный (`ex_title_1/2`) | Оставить как служебные для админки; из `translation.py` можно убрать |
| `SampleQuestion.text` (TextField, 🌐) | Подходит. Для TeX нужен единый формат (`$…$`) | Без изменений |

---

## 8. Нет в моделях, но есть на фронте

| Что на фронте | Где | Предложение |
|---|---|---|
| Форма заявки (имя + телефон) «Prep Course» | `prep-course.html` (`#enrollForm`), сейчас пишет в `localStorage` | Нужна модель `Lead` (`name`, `phone`, `created_at`), если заявки должны попадать в БД. Вопрос В9 |
| Цена и пробный период курса | `prep-landing.html` | По `unigo-prep-product.md` это текст лендинга. Модели не нужны, пока тариф один |

---

## 9. `translation.py` — что поправить при изменениях

| Действие | Модель | Поля |
|---|---|---|
| Убрать | `Direction` | `jobs` (→ `DirectionJob.name`) |
| Убрать | `UniversityTrack` | `statistics`, `achievements` |
| Убрать | `Instruction` | `text` (материал уже языковой) |
| Убрать (по желанию) | `SampleTest` | `title`, `desc` (не выводятся) |
| Добавить | `Direction` | `short_desc` |
| Добавить | `DirectionJob` | `name` |
| Добавить | `TrackSubject` | `goal_chip` |
| Добавить | `QuestionTopic` | `name` |
| Добавить | `University` | `country` (если В2 = да) |
| Оставить | `SampleAnswer` | `text`, `analiz` (пустые значения допустимы) |
| Не переводить | `Analiz_Steps.math` | формулы одинаковы на всех языках |

Порядок при реализации: сначала править `models.py` и `translation.py`, затем `makemigrations` (папка `migrations/` в `.gitignore`, добавлять через `git add -f`) и `update_translation_fields`. Тест `core` проверяет, что в `translation.py` нет удалённых полей и нет незамигрированных изменений.

---

## 10. Админка (`core/admin/*.py`)

| Файл | Что поправить |
|---|---|
| `university.py` → `DirectionAdmin` | `search_fields` и `fieldsets` содержат `jobs` → заменить на inline `DirectionJob` (`TranslationTabularInline`); добавить `short_desc`, `category`, `employment_rate`, `icon` |
| `university.py` → `UniversityAdmin` | Добавить `short_name`, `students_count`, (`country`); в `list_display` показывать `short_name` |
| `university.py` → `UniversityTrackAdmin` | Убрать `statistics`, `achievements` вместе с группой «Описание и показатели» (оставить `desc`); `bg_img` необязательный |
| `university.py` → `TrackSubjectInline` | `fields` дополнить `goal_chip`, `order` |
| `subjectMaterial.py` → `SubjectAdmin` | Добавить `icon`, `color` |
| `subjectMaterial.py` → `TopicMaterialInline` / `TopicMaterialAdmin` | Добавить `video_count`, `video_desc`, `pdf_desc`; `language` как выбор из списка |
| `subjectMaterial.py` → `InstructionInline` / `InstructionAdmin` | Добавить `title`; перейти с `TranslationTabularInline` на обычный `TabularInline`, когда перевод будет убран |
| `exam.py` → `EntranceExamAdmin` | Добавить `duration_minutes`, `total_questions` |
| `testing.py` → `AnalizStepsInline` / `AnalizStepsAdmin` | Перенести inline из ответа в вопрос, добавить `math`; в `SampleAnswerInline` добавить `order` |
| `testing.py` → `SampleQuestionAdmin` | Добавить `topic` |

---

## Ответы владельца (2026-12-12)

- В1: FK на Direction. В3: ключ `icon`. В4: `bg_img` программы остаётся обязательным, front использует его.
- В5: метка трека берётся из `track_name`. В6: материалы общие для предмета, к программам не привязаны.
- **В7: пока не решено, не трогаем (напомнить владельцу).**
- В9: модель `Lead` нужна (добавлена, миграция 0005).

## Открытые вопросы для владельца (исходный список)

- **В1.** `DirectionJob` связывать с **Direction** (по скриншоту) или всё же с University?
- **В2.** Нужна ли отдельная `University.country` (карточки и поиск на `universities.html`) помимо `location`?
- **В3.** Иконка направления: ключ `icon` (SVG из `media.js`) или загружаемый `logo`?
- **В4.** `UniversityTrack.bg_img`: убрать или оставить необязательным (фон программы = фон вуза)?
- **В5.** Откуда брать метку «Italian track»: из `track_name` или новое поле?
- **В6.** Материалы (видео, PDF, шаги) общие для предмета или свои для каждой программы?
- **В7.** Экзамен привязан к программе (`UniversityTrack`) или к вузу?
- **В8.** Шаги разбора только для вопроса или для каждого варианта?
- **В9.** Нужна ли модель `Lead` для заявок с формы курса?
