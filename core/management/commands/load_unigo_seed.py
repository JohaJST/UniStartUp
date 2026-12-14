"""Загрузка seed UniGo (core/seed/unigo-notion-by-models.json) в БД.

Команда идемпотентна: повторный запуск обновляет уже загруженные записи по
натуральному ключу (не создаёт дубликатов) и не удаляет ничего.

Исключение — пробный экзамен (PROTECTED): его правят в админке, поэтому уже существующие
записи (экзамен с привязкой к программам, тест, вопросы, варианты, шаги, темы) повторный
запуск не трогает; добавляются только недостающие. Затереть правки админки данными seed
можно только явным флагом --overwrite-exam.
"""
import json
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from core import models

BASE = Path(settings.BASE_DIR)
DEFAULT_SEED = BASE / "core" / "seed" / "unigo-notion-by-models.json"
STATIC_LOGOS = BASE / "static" / "images" / "universities" / "logos"
STATIC_UNI_BG = BASE / "static" / "images" / "universities" / "bg"
STATIC_TRACK_BG = BASE / "static" / "images" / "turin_bg.jpg"
TRACK_BG_NAME = "tracks/backgrounds/default-track-bg.jpg"

# секция: (модель, {FK-поле: секция}, {M2M-поле: секция}, поля натурального ключа)
STEPS = {
    "Direction": (models.Direction, {}, {}, ("name_en",)),
    "DirectionJob": (models.DirectionJob, {"direction": "Direction"}, {}, ("direction", "order")),
    "University": (models.University, {}, {}, ("name_en",)),
    "Faculty": (models.Faculty, {"university": "University"}, {}, ("university", "name_en")),
    "UniversityTrack": (
        models.UniversityTrack,
        {"university": "University", "faculty": "Faculty", "direction": "Direction"},
        {},
        ("university", "track_name_en"),
    ),
    "Subject": (models.Subject, {}, {}, ("name_en",)),
    "TrackSubject": (
        models.TrackSubject,
        {"university_track": "UniversityTrack", "subject": "Subject"},
        {},
        ("university_track", "subject"),
    ),
    "TopicMaterial": (models.TopicMaterial, {"subject": "Subject"}, {}, ("subject", "language")),
    "Instruction": (models.Instruction, {"topic_material": "TopicMaterial"}, {}, ("topic_material", "num")),
    "QuestionTopic": (models.QuestionTopic, {}, {}, ("name_en",)),
    "EntranceExam": (models.EntranceExam, {}, {"university_tracks": "UniversityTrack"}, ("name_en",)),
    "SampleTest": (models.SampleTest, {"entrance_exam": "EntranceExam"}, {}, ("entrance_exam", "title_en")),
    "SampleQuestion": (
        models.SampleQuestion,
        {"sample_test": "SampleTest", "topic": "QuestionTopic"},
        {},
        ("sample_test", "text_en"),
    ),
    "SampleAnswer": (models.SampleAnswer, {"sample_question": "SampleQuestion"}, {}, ("sample_question", "order")),
    "Analiz_Steps": (models.Analiz_Steps, {"question": "SampleQuestion"}, {}, ("question", "step_num")),
}


STEPS_KEYS = {m: k for m, _, _, k in STEPS.values()}

# секции, которыми владеет админка: существующее не перезаписываем без --overwrite-exam
PROTECTED = {"QuestionTopic", "EntranceExam", "SampleTest", "SampleQuestion", "SampleAnswer", "Analiz_Steps"}


# у этих секций родитель (поле) владеет детьми
OWNER = {"SampleTest": "entrance_exam", "SampleQuestion": "sample_test", "SampleAnswer": "sample_question", "Analiz_Steps": "question"}


class Command(BaseCommand):
    help = "Идемпотентно загружает seed UniGo в БД и копирует логотипы/фон в MEDIA_ROOT."

    def add_arguments(self, parser):
        parser.add_argument("--file", default=str(DEFAULT_SEED), help="Путь к JSON seed.")
        parser.add_argument(
            "--overwrite-exam",
            action="store_true",
            help="Перезаписать пробный экзамен (вопросы, варианты, шаги, привязку к программам) данными seed, "
            "затерев правки админки.",
        )
        parser.add_argument("--skip-media", action="store_true", help="Не копировать картинки в MEDIA_ROOT.")

    def handle(self, *args, **options):
        path = Path(options["file"])
        if not path.exists():
            raise CommandError(f"Нет файла {path}")
        data = json.loads(path.read_text(encoding="utf-8"))
        order = data.get("_readme", {}).get("load_order") or list(STEPS)
        unknown = [s for s in order if s not in STEPS]
        if unknown:
            raise CommandError(f"Неизвестные секции в seed: {unknown}")

        with transaction.atomic():
            objs = {}  # {секция: {ref: объект}}
            kept = {}  # {секция: {ref}}: записи, оставленные как в админке
            for section in order:
                model, fks, m2ms, key_fields = STEPS[section]
                objs[section] = {}
                kept[section] = set()
                created = updated = skipped = 0
                protected = section in PROTECTED and not options["overwrite_exam"]
                for position, row in enumerate(data[section], 1):
                    fields = dict(row["fields"])
                    if protected and OWNER.get(section):
                        # дети уже существующего родителя не трогаем: админ мог удалить или добавить строки
                        owner = OWNER[section]
                        if fields.get(owner) in kept[fks[owner]]:
                            self.mark_legacy(section, model, row, fks, objs)
                            kept[section].add(row["ref"])
                            skipped += 1
                            continue
                    for name, target in fks.items():
                        ref = fields.get(name)
                        if ref is not None:
                            try:
                                fields[name] = objs[target][ref]
                            except KeyError:
                                raise CommandError(f"{section} {row['ref']!r}: нет {target} с ref {ref!r}")
                    if section == "SampleQuestion":
                        fields.setdefault("order", position)
                    lookup = {k: fields.pop(k) for k in key_fields}
                    existing = self.find_existing(model, row["ref"], lookup) if hasattr(model, "seed_ref") else None
                    if existing is None and not hasattr(model, "seed_ref"):
                        existing = model.objects.filter(**lookup).first()
                    if existing is not None and protected:
                        if hasattr(model, "seed_ref") and existing.seed_ref is None:
                            model.objects.filter(pk=existing.pk).update(seed_ref=row["ref"])  # пометка старой записи
                        objs[section][row["ref"]] = existing
                        kept[section].add(row["ref"])
                        skipped += 1
                        continue
                    if hasattr(model, "seed_ref"):
                        fields["seed_ref"] = row["ref"]
                    if existing is None:
                        obj = model.objects.create(**lookup, **fields)
                        created += 1
                    else:
                        obj = existing
                        if section == "University" and obj.bg:
                            fields.pop("bg", None)  # фон, загруженный в админке, seed не затирает
                        for k, v in {**lookup, **fields}.items():
                            setattr(obj, k, v)
                        obj.save()
                        updated += 1
                    objs[section][row["ref"]] = obj
                    for name, target in m2ms.items():
                        getattr(obj, name).set([objs[target][r] for r in row.get(name, [])])
                extra = f", оставлено как в админке {skipped}" if protected else ""
                self.stdout.write(f"{section}: создано {created}, обновлено {updated}{extra}")

        if not options["skip_media"]:
            self.copy_media(data)
        self.stdout.write(self.style.SUCCESS("Seed загружен."))

    def mark_legacy(self, section, model, row, fks, objs):
        """Запись без seed_ref под оставленным родителем: ставим метку, чтобы правка текста не дала дубликат."""
        if not hasattr(model, "seed_ref"):
            return
        fields = dict(row["fields"])
        try:
            for name, target in fks.items():
                if fields.get(name) is not None:
                    fields[name] = objs[target][fields[name]]
        except KeyError:
            return
        key = {k: fields[k] for k in STEPS_KEYS[model]}
        obj = self.find_existing(model, row["ref"], key)
        if obj is not None:
            objs[section][row["ref"]] = obj  # нужен детям (внешний ключ)
            if obj.seed_ref is None:
                model.objects.filter(pk=obj.pk).update(seed_ref=row["ref"])

    @staticmethod
    def find_existing(model, ref, lookup):
        """Запись по seed_ref; у записей, созданных до появления seed_ref, — по натуральному ключу."""
        obj = model.objects.filter(seed_ref=ref).first()
        if obj is None:
            obj = model.objects.filter(seed_ref__isnull=True, **lookup).first()
        return obj

    def copy_media(self, data):
        media_root = Path(settings.MEDIA_ROOT)
        for row in data.get("University", []):
            logo = row["fields"].get("logo")
            if logo:
                self.copy_file(STATIC_LOGOS / Path(logo).name, media_root / logo)
            bg = row["fields"].get("bg")
            if bg:
                self.copy_file(STATIC_UNI_BG / Path(bg).name, media_root / bg)
        self.copy_file(STATIC_TRACK_BG, media_root / TRACK_BG_NAME)
        for row in data.get("SampleQuestion", []):  # рисунки вопросов пробного экзамена
            target, source = row["fields"].get("img"), row.get("_img_source")
            if target and source:
                self.copy_file(BASE / "static" / source, media_root / target)

    def copy_file(self, source, target):
        if not source.exists():
            self.stderr.write(self.style.WARNING(f"Нет файла {source}"))
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
