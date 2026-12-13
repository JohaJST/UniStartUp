# Структура Django models (приложение `core`)

Источник: `core/models/*.py`, `core/translation.py`, миграции (в git не хранятся, создаются `makemigrations`).
Все модели наследуют `TimeStampedModel` (абстрактная): `created_at` (`DateTimeField`, `auto_now_add`) и `updated_at` (`DateTimeField`, `auto_now`). Эти два поля есть у каждой модели и ниже не повторяются. PK везде — автоматический `id`.

Обозначения: **обяз.** = `null=False, blank=False` без default; «необяз.» = `null=True, blank=True`. 🌐 = поле переводимое (django-modeltranslation, колонки `<поле>_uz/_ru/_en`; порядок fallback uz → ru → en, язык по умолчанию `uz`).

## Схема связей

```mermaid
erDiagram
    University ||--o{ Faculty : "faculties (CASCADE)"
    University ||--o{ UniversityTrack : "tracks (CASCADE)"
    Faculty |o--o{ UniversityTrack : "tracks (SET_NULL, необяз.)"
    Direction ||--o{ UniversityTrack : "tracks (PROTECT)"
    Direction ||--o{ DirectionJob : "jobs (CASCADE)"

    UniversityTrack ||--o{ TrackSubject : "track_subjects (CASCADE)"
    Subject ||--o{ TrackSubject : "track_subjects (PROTECT)"

    UniversityTrack }o--o{ EntranceExam : "entrance_exams (M2M)"
    EntranceExam ||--o{ ExamSubjectRule : "subject_rules (CASCADE)"
    Subject ||--o{ ExamSubjectRule : "exam_rules (PROTECT)"

    Subject ||--o{ TopicMaterial : "materials (CASCADE)"
    TopicMaterial ||--o{ Instruction : "instructions (CASCADE)"

    EntranceExam ||--o{ SampleTest : "sample_tests (CASCADE)"
    SampleTest ||--o{ SampleQuestion : "questions (CASCADE)"
    SampleQuestion ||--o{ SampleAnswer : "answers (CASCADE)"
    SampleQuestion ||--o{ Analiz_Steps : "steps (CASCADE)"
    QuestionTopic |o--o{ SampleQuestion : "questions (SET_NULL)"
```

Иерархия: **University → Faculty → UniversityTrack** (Faculty необязателен у программы) и **Direction → UniversityTrack**. `UniversityTrack` — центральная модель: к ней привязаны предметы (`TrackSubject`) и вступительные экзамены (`EntranceExam`).

Через `through`-модели объявлены M2M:
- `UniversityTrack.subjects` ↔ `Subject` через `TrackSubject` (`related_name="university_tracks"`)
- `EntranceExam.subjects` ↔ `Subject` через `ExamSubjectRule` (`related_name="entrance_exams"`)

## Университеты и направления (`core/models/university.py`)

### Direction — `db_table="direction"`, «Направление»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `name` | CharField(255) | да | 🌐 |
| `short_desc` | CharField(255), слоган для списка | нет | 🌐 |
| `desc` | TextField | нет | 🌐 |
| `category` | CharField(20), choices: `texnik`/`aniq`/`sanat`/`gumanitar`, default `texnik` | да (default) | |
| `icon` | CharField(30), choices (ключи иконок `media.js`), default `it` | да (default) | |
| `logo` | ImageField(`directions/logos/`, 255) | нет | |
| `bg_img` | ImageField(`directions/bg/`, 255) | нет | |

Обратные связи: `tracks` (UniversityTrack), `jobs` (DirectionJob). `employment_rate` и `general_achievements` не нужны (решение владельца).

### DirectionJob — `db_table="direction_job"`, «Профессия направления»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `direction` | FK → Direction, CASCADE, `related_name="jobs"` | да | |
| `name` | CharField(255) | да | 🌐 |
| `order` | PositiveSmallIntegerField, default `0` | нет (default) | |

Показывается плашками в hero `direction-detail.html`.

### University — `db_table="university"`, «Университет»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `name` | CharField(255), полное название | да | 🌐 |
| `short_name` | CharField(50), «TTPU» | нет | |
| `desc` | TextField | нет | 🌐 |
| `website_url` | URLField(500) | нет | |
| `logo` | ImageField(`universities/logos/`, 255) | нет | |
| `bg` | ImageField(`universities/bg/`, 255) | нет | |
| `country` | CharField(255) | нет | 🌐 |
| `location` | CharField(255) | да | 🌐 |
| `students_count` | PositiveIntegerField | нет | |
| `phone` | CharField(255) | нет | |

Закомментированы: `kvota`, `applications`.
Обратные связи: `faculties`, `tracks`.

### Faculty — `db_table="faculty"`, «Факультет»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `university` | FK → University, CASCADE, `related_name="faculties"` | да | |
| `name` | CharField(255), verbose «Название» | да | 🌐 |
| `desc` | TextField, verbose «Описание» | нет | 🌐 |
| `order` | PositiveSmallIntegerField, default `0` | нет (default) | |

Meta: `ordering = ("university", "order", "name")`; `UniqueConstraint(university, name)` — `uniq_faculty_name_per_university`.
Обратная связь: `tracks`.

### UniversityTrack — `db_table="university_track"`, «Программа обучения»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `university` | FK → University, CASCADE, `related_name="tracks"` | да | |
| `faculty` | FK → Faculty, **SET_NULL**, `null/blank`, `related_name="tracks"` | нет | |
| `direction` | FK → Direction, **PROTECT**, `related_name="tracks"` | да | |
| `track_name` | CharField(255) | да | 🌐 |
| `desc` | TextField | нет | 🌐 |
| `foundation_years` | PositiveSmallIntegerField | нет | |
| `bachelor_years` | PositiveSmallIntegerField | да | |
| `bg_img` | ImageField(`tracks/backgrounds/`, 255) | да | |
| `subjects` | M2M → Subject through TrackSubject | — | |

Обратные связи: `track_subjects`, `entrance_exams`.
Примечание: БД не проверяет, что `faculty.university == university` — это нужно контролировать в админке/коде.

## Предметы и материалы (`core/models/subjectMaterial.py`)

### Subject — `db_table="subject"`, «Предмет»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `name` | CharField(255) | да | 🌐 |
| `icon` | CharField(30), choices `calc`/`atom`/`lang`/`brain`, default `calc` | да (default) | |

Цвет плитки задаётся в шаблоне (`{% for %}`), в модели не хранится.
Обратные связи: `track_subjects`, `exam_rules`, `materials`, `university_tracks`, `entrance_exams`.

### TrackSubject — `db_table="track_subject"`, «Предмет программы» (through)
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `university_track` | FK → UniversityTrack, CASCADE, `related_name="track_subjects"` | да | |
| `subject` | FK → Subject, PROTECT, `related_name="track_subjects"` | да | |
| `target_level` | CharField(255) | нет | 🌐 |
| `goal_chip` | CharField(100), бейдж «Цель: …» | нет | 🌐 |
| `avg_completion_time` | CharField(100) | нет | 🌐 |
| `order` | PositiveSmallIntegerField, default `0` | нет (default) | |

Уникальность пары: `uniq_subject_per_track`.

### TopicMaterial — `db_table="topic_material"`, «Учебный материал»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `subject` | FK → Subject, CASCADE, `related_name="materials"` | да | |
| `language` | CharField(2), choices `uz`/`ru`/`en` — язык самого материала | да | нет |
| `youtube_url` | URLField(500) | нет | |
| `video_count` | PositiveSmallIntegerField | нет | |
| `video_desc` | TextField | нет | |
| `pdf_desc` | TextField | нет | |
| `book_pdf` | FileField(`materials/books/`, 500) | нет | |

Уникальность: `uniq_material_language_per_subject` (subject, language). Обратная связь: `instructions`.

### Instruction — `db_table="instructions"`, «Инструкция»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `topic_material` | FK → TopicMaterial, CASCADE, `related_name="instructions"` | да | |
| `title` | CharField(255) | да | нет |
| `desc` | TextField | нет | нет |
| `num` | SmallIntegerField, default `0` | нет (default) | |

Перевода нет: язык задаёт `TopicMaterial.language`.

## Вступительные экзамены (`core/models/exam.py`)

### EntranceExam — `db_table="entrance_exam"`, «Вступительный экзамен»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `university_tracks` | M2M → UniversityTrack, `related_name="entrance_exams"`, blank | нет | Один экзамен и его пробные тесты общие для нескольких программ (миграция 0007) |
| `name` | CharField(255) | да | 🌐 |
| `desc` | TextField | нет | 🌐 |
| `correct_points` | DecimalField(5, 2) | да | |
| `penalty_points` | DecimalField(5, 2) | да | |
| `skip_points` | DecimalField(5, 2), default `0.00` | нет (default) | |
| `duration_minutes` | PositiveSmallIntegerField | нет | |
| `total_questions` | PositiveSmallIntegerField | нет | |
| `subjects` | M2M → Subject through ExamSubjectRule | — | |

Обратные связи: `subject_rules`, `sample_tests`.

### ExamSubjectRule — `db_table="exam_subject_rule"`, «Правило предмета на экзамене» (through)
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `entrance_exam` | FK → EntranceExam, CASCADE, `related_name="subject_rules"` | да | |
| `subject` | FK → Subject, PROTECT, `related_name="exam_rules"` | да | |
| `questions_count` | PositiveIntegerField | да | |

## Пробные тесты (`core/models/testing.py`)

### SampleTest — `db_table="sample_test"`, «Пробный тест»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `entrance_exam` | FK → EntranceExam, CASCADE, `related_name="sample_tests"` | да | |
| `title` | CharField(255) | да | 🌐 |
| `desc` | TextField | нет | 🌐 |

### QuestionTopic — `db_table="question_topic"`, «Тема вопроса»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `name` | CharField(255) | да | 🌐 |
| `icon` | CharField(100), символ/HTML | нет | |

### SampleQuestion — `db_table="sample_question"`, «Вопрос теста»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `sample_test` | FK → SampleTest, CASCADE, `related_name="questions"` | да | |
| `topic` | FK → QuestionTopic, SET_NULL, `related_name="questions"` | нет | |
| `text` | TextField | да | 🌐 |
| `img` | ImageField(`tests/questions/`, 500) | нет | |

Обратные связи: `answers`, `steps`.

### SampleAnswer — `db_table="sample_answer"`, «Вариант ответа»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `sample_question` | FK → SampleQuestion, CASCADE, `related_name="answers"` | да | |
| `order` | PositiveSmallIntegerField, default `0` | нет (default) | |
| `text` | TextField | да | 🌐 |
| `img` | ImageField(`tests/answers/`, 500) | нет | |
| `is_correct` | BooleanField, default `False` | нет (default) | |
| `why` | CharField(255) — почему вариант неверный | нет | 🌐 |
| `analiz` | TextField — расширенное объяснение | нет | 🌐 |

### Analiz_Steps — `db_table="sample_analiz_steps"`, «Анализ Шаги Ответа»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `question` | FK → SampleQuestion, CASCADE, `related_name="steps"` | да | |
| `step_num` | SmallIntegerField | да | |
| `text` | TextField | да | 🌐 |
| `math` | TextField, формула TeX | нет | нет |
| `img` | ImageField(`tests/steps/`, 500) | нет | |

## Заявки (`core/models/lead.py`)

### Lead — `db_table="lead"`, «Заявка»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `name` | CharField(255) | да | |
| `phone` | CharField(50) | да | |
| `track` | CharField(50), выбранный трек в форме | нет | |
| `is_processed` | BooleanField, default `False` | нет (default) | |

Создаётся через `POST /api/lead/` (JSON `{name, phone}`, CSRF-токен в заголовке `X-CSRFToken`) из формы `#lpLeadForm` в pop-up `.lp-modal__box` на `prep-landing.html`.

## Переводимые поля (`core/translation.py`)

| Модель | Поля |
|---|---|
| Direction | `name`, `short_desc`, `desc` |
| DirectionJob | `name` |
| University | `name`, `desc`, `country`, `location` |
| Faculty | `name`, `desc` |
| UniversityTrack | `track_name`, `desc` |
| Subject | `name` |
| TrackSubject | `target_level`, `goal_chip`, `avg_completion_time` |
| EntranceExam | `name`, `desc` |
| SampleTest | `title`, `desc` |
| QuestionTopic | `name` |
| SampleQuestion | `text` |
| SampleAnswer | `text`, `analiz`, `why` |
| Analiz_Steps | `text` |

Не переводятся: `TopicMaterial` и `Instruction` (своё поле `language`), `ExamSubjectRule`, а также числа, URL, файлы и изображения.
Подробнее про язык и переводы: [`docs/i18n.md`](i18n.md).

## Политика удаления (on_delete) — коротко

- **CASCADE**: University→Faculty/Track, Track→TrackSubject/EntranceExam, EntranceExam→ExamSubjectRule/SampleTest, Subject→TopicMaterial, TopicMaterial→Instruction, SampleTest→Question→Answer→Analiz_Steps.
- **PROTECT**: `UniversityTrack.direction`, `TrackSubject.subject`, `ExamSubjectRule.subject` (нельзя удалить направление/предмет, пока они используются).
- **SET_NULL**: `UniversityTrack.faculty`.

## Заметки

- Пользовательских моделей (студент, результат экзамена и т. п.) в `core` пока нет — только справочные данные и пробные тесты.
- Файлы миграций в `.gitignore` (`core/migrations/*`, кроме `__init__.py`): порядок `makemigrations` → `migrate` → `load_unigo_seed`.
