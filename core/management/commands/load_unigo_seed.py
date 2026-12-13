"""Загрузка seed UniGo (core/seed/unigo-notion-by-models.json) в БД.

Команда идемпотентна: повторный запуск обновляет уже загруженные записи по
натуральному ключу (не создаёт дубликатов) и не удаляет ничего.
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


class Command(BaseCommand):
    help = "Идемпотентно загружает seed UniGo в БД и копирует логотипы/фон в MEDIA_ROOT."

    def add_arguments(self, parser):
        parser.add_argument("--file", default=str(DEFAULT_SEED), help="Путь к JSON seed.")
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
            for section in order:
                model, fks, m2ms, key_fields = STEPS[section]
                objs[section] = {}
                created = updated = 0
                for row in data[section]:
                    fields = dict(row["fields"])
                    for name, target in fks.items():
                        ref = fields.get(name)
                        if ref is not None:
                            try:
                                fields[name] = objs[target][ref]
                            except KeyError:
                                raise CommandError(f"{section} {row['ref']!r}: нет {target} с ref {ref!r}")
                    lookup = {k: fields.pop(k) for k in key_fields}
                    obj, was_created = model.objects.update_or_create(defaults=fields, **lookup)
                    objs[section][row["ref"]] = obj
                    created += was_created
                    updated += not was_created
                    for name, target in m2ms.items():
                        getattr(obj, name).set([objs[target][r] for r in row.get(name, [])])
                self.stdout.write(f"{section}: создано {created}, обновлено {updated}")

        if not options["skip_media"]:
            self.copy_media(data)
        self.stdout.write(self.style.SUCCESS("Seed загружен."))

    def copy_media(self, data):
        media_root = Path(settings.MEDIA_ROOT)
        for row in data.get("University", []):
            logo = row["fields"].get("logo")
            if logo:
                self.copy_file(STATIC_LOGOS / Path(logo).name, media_root / logo)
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
