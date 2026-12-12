# Структура Django models (приложение `core`)

Источник: `core/models/*.py`, `core/translation.py`, миграции `0001`–`0003` (ветка `claude`).
Все модели наследуют `TimeStampedModel` (абстрактная): `created_at` (`DateTimeField`, `auto_now_add`) и `updated_at` (`DateTimeField`, `auto_now`). Эти два поля есть у каждой модели и ниже не повторяются. PK везде — автоматический `id`.

Обозначения: **обяз.** = `null=False, blank=False` без default; «необяз.» = `null=True, blank=True`. 🌐 = поле переводимое (django-modeltranslation, колонки `<поле>_uz/_ru/_en`; порядок fallback uz → ru → en, язык по умолчанию `uz`).

## Схема связей

```mermaid
erDiagram
    University ||--o{ Faculty : "faculties (CASCADE)"
    University ||--o{ UniversityTrack : "tracks (CASCADE)"
    Faculty |o--o{ UniversityTrack : "tracks (SET_NULL, необяз.)"
    Direction ||--o{ UniversityTrack : "tracks (PROTECT)"

    UniversityTrack ||--o{ TrackSubject : "track_subjects (CASCADE)"
    Subject ||--o{ TrackSubject : "track_subjects (PROTECT)"

    UniversityTrack ||--o{ EntranceExam : "entrance_exams (CASCADE)"
    EntranceExam ||--o{ ExamSubjectRule : "subject_rules (CASCADE)"
    Subject ||--o{ ExamSubjectRule : "exam_rules (PROTECT)"

    Subject ||--o{ TopicMaterial : "materials (CASCADE)"
    TopicMaterial ||--o{ Instruction : "instructions (CASCADE)"

    EntranceExam ||--o{ SampleTest : "sample_tests (CASCADE)"
    SampleTest ||--o{ SampleQuestion : "questions (CASCADE)"
    SampleQuestion ||--o{ SampleAnswer : "answers (CASCADE)"
    SampleAnswer ||--o{ Analiz_Steps : "analiz_steps (CASCADE)"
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
| `logo` | ImageField(`directions/logos/`, 255) | нет | |
| `bg_img` | ImageField(`directions/bg/`, 255) | нет | |
| `desc` | CharField(255) | нет | 🌐 |
| `jobs` | CharField(255) | нет | 🌐 |

Закомментированы (не в БД): `employment_rate`, `general_achievements`.
Обратная связь: `tracks` (UniversityTrack).

### University — `db_table="university"`, «Университет»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `name` | CharField(255) | да | 🌐 |
| `desc` | TextField | нет | 🌐 |
| `website_url` | URLField(500) | нет | |
| `logo` | ImageField(`universities/logos/`, 255) | да | |
| `bg` | ImageField(`universities/bg/`, 255) | да | |
| `location` | CharField(255) | да | 🌐 |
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
| `statistics` | TextField | нет | 🌐 |
| `achievements` | TextField | нет | 🌐 |
| `bg_img` | ImageField(`tracks/backgrounds/`, 255) | да | |
| `subjects` | M2M → Subject through TrackSubject | — | |

Обратные связи: `track_subjects`, `entrance_exams`.
Примечание: БД не проверяет, что `faculty.university == university` — это нужно контролировать в админке/коде.

## Предметы и материалы (`core/models/subjectMaterial.py`)

### Subject — `db_table="subject"`, «Предмет»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `name` | CharField(255) | да | 🌐 |

Обратные связи: `track_subjects`, `exam_rules`, `materials`, `university_tracks`, `entrance_exams`.

### TrackSubject — `db_table="track_subject"`, «Предмет программы» (through)
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `university_track` | FK → UniversityTrack, CASCADE, `related_name="track_subjects"` | да | |
| `subject` | FK → Subject, PROTECT, `related_name="track_subjects"` | да | |
| `target_level` | TextField | нет | 🌐 |
| `avg_completion_time` | CharField(100) | нет | 🌐 |

Уникальности на пару (track, subject) нет.

### TopicMaterial — `db_table="topic_material"`, «Учебный материал»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `subject` | FK → Subject, CASCADE, `related_name="materials"` | да | |
| `language` | CharField(50) — язык самого материала | да | нет |
| `youtube_url` | URLField(500) | нет | |
| `book_pdf` | FileField(`materials/books/`, 500) | нет | |

Обратная связь: `instructions`.

### Instruction — `db_table="instructions"`, «Инструкция»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `topic_material` | FK → TopicMaterial, CASCADE, `related_name="instructions"` | да | |
| `text` | CharField(255) | да | 🌐 |
| `num` | SmallIntegerField | нет | |

## Вступительные экзамены (`core/models/exam.py`)

### EntranceExam — `db_table="entrance_exam"`, «Вступительный экзамен»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `university_track` | FK → UniversityTrack, CASCADE, `related_name="entrance_exams"` | да | |
| `name` | CharField(255) | да | 🌐 |
| `desc` | TextField | нет | 🌐 |
| `correct_points` | DecimalField(5, 2) | да | |
| `penalty_points` | DecimalField(5, 2) | да | |
| `skip_points` | DecimalField(5, 2), default `0.00` | нет (default) | |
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

### SampleQuestion — `db_table="sample_question"`, «Вопрос теста»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `sample_test` | FK → SampleTest, CASCADE, `related_name="questions"` | да | |
| `text` | TextField | да | 🌐 |
| `img` | ImageField(`tests/questions/`, 500) | нет | |

### SampleAnswer — `db_table="sample_answer"`, «Вариант ответа»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `sample_question` | FK → SampleQuestion, CASCADE, `related_name="answers"` | да | |
| `text` | TextField | да | 🌐 |
| `img` | ImageField(`tests/answers/`, 500) | нет | |
| `is_correct` | BooleanField, default `False` | нет (default) | |
| `analiz` | CharField(255) — краткое объяснение | да | 🌐 |

### Analiz_Steps — `db_table="sample_analiz_steps"`, «Анализ Шаги Ответа»
| Поле | Тип | Обяз. | 🌐 |
|---|---|---|---|
| `step_num` | SmallIntegerField | да | |
| `text` | CharField(255) | да | 🌐 |
| `img` | ImageField (без `upload_to`) | нет | |
| `answer` | FK → SampleAnswer, CASCADE, `related_name="analiz_steps"` | да | |

## Переводимые поля (`core/translation.py`)

| Модель | Поля |
|---|---|
| Direction | `name`, `desc`, `jobs` |
| University | `name`, `desc`, `location` |
| Faculty | `name`, `desc` |
| UniversityTrack | `track_name`, `desc`, `statistics`, `achievements` |
| Subject | `name` |
| TrackSubject | `target_level`, `avg_completion_time` |
| Instruction | `text` |
| EntranceExam | `name`, `desc` |
| SampleTest | `title`, `desc` |
| SampleQuestion | `text` |
| SampleAnswer | `text`, `analiz` |
| Analiz_Steps | `text` |

Не переводятся: `TopicMaterial` (своё поле `language`), `ExamSubjectRule`, а также числа, URL, файлы и изображения.
Подробнее про язык и переводы: [`docs/i18n.md`](i18n.md).

## Политика удаления (on_delete) — коротко

- **CASCADE**: University→Faculty/Track, Track→TrackSubject/EntranceExam, EntranceExam→ExamSubjectRule/SampleTest, Subject→TopicMaterial, TopicMaterial→Instruction, SampleTest→Question→Answer→Analiz_Steps.
- **PROTECT**: `UniversityTrack.direction`, `TrackSubject.subject`, `ExamSubjectRule.subject` (нельзя удалить направление/предмет, пока они используются).
- **SET_NULL**: `UniversityTrack.faculty`.

## Заметки

- Пользовательских моделей (студент, результат экзамена и т. п.) в `core` пока нет — только справочные данные и пробные тесты.
- Папка `migrations/` в `.gitignore`: новые миграции добавлять через `git add -f`.
