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
