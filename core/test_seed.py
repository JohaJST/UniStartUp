"""Проверка загрузчика seed.  Запуск:  python manage.py test core.test_seed"""

import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from core import models


class LoadUnigoSeedTests(TestCase):
    def setUp(self):
        self.media = tempfile.TemporaryDirectory()
        self.addCleanup(self.media.cleanup)
        override = override_settings(MEDIA_ROOT=self.media.name)
        override.enable()
        self.addCleanup(override.disable)

    def load(self, *args):
        call_command("load_unigo_seed", *args, stdout=StringIO(), stderr=StringIO())

    def test_counts(self):
        self.load()
        expected = {
            models.Direction: 31, models.DirectionJob: 65, models.University: 10,
            models.Faculty: 31, models.UniversityTrack: 137, models.Subject: 4,
            models.QuestionTopic: 6, models.EntranceExam: 1, models.SampleTest: 1,
            models.SampleQuestion: 6, models.SampleAnswer: 26, models.Analiz_Steps: 23,
        }
        for model, count in expected.items():
            self.assertEqual(model.objects.count(), count, model.__name__)
        self.assertEqual(models.EntranceExam.objects.get().university_tracks.count(), 12)

    def test_media_files_copied(self):
        self.load()
        media = Path(self.media.name)
        self.assertTrue((media / "tracks/backgrounds/default-track-bg.jpg").exists())
        for university in models.University.objects.exclude(logo=""):
            self.assertTrue((media / university.logo.name).exists(), university.logo.name)

    def test_second_run_requires_reset(self):
        self.load()
        with self.assertRaises(CommandError):
            self.load()
        self.load("--reset")
        self.assertEqual(models.UniversityTrack.objects.count(), 137)
