"""Пробный экзамен из БД: JSON /api/exam/<id>/sample/ совпадает со static/data/sample-exam.json."""

import json
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

from core.models import EntranceExam, SampleAnswer, SampleQuestion, SampleTest
from core.testing_data import make_site_data

ORIGINAL = json.loads((Path(settings.BASE_DIR) / "static/data/sample-exam.json").read_text(encoding="utf-8"))
LANGS = ("uz", "ru", "en")


def as_tr(v):
    if v is None:
        return None
    return v if isinstance(v, dict) else {c: v for c in LANGS}


class SampleExamFromDbTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.TemporaryDirectory()
        cls._ctx = override_settings(MEDIA_ROOT=cls._media.name)
        cls._ctx.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._ctx.disable()
        cls._media.cleanup()

    @classmethod
    def setUpTestData(cls):
        call_command("load_unigo_seed", verbosity=0)
        cls.exam = EntranceExam.objects.get(sample_tests__isnull=False)
        cls.data = None

    def get(self, pk=None):
        return self.client.get(f"/api/exam/{pk or self.exam.pk}/sample/")

    def test_json_matches_original_file(self):
        r = self.get()
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "application/json")
        d = r.json()
        self.assertEqual(d["config"], ORIGINAL["config"])
        self.assertEqual(len(d["questions"]), len(ORIGINAL["questions"]))
        for got, want in zip(d["questions"], ORIGINAL["questions"]):
            ctx = f"вопрос {want['id']}"
            self.assertEqual(got["text"], as_tr(want["text"]), ctx)
            self.assertEqual(got["options"], [as_tr(o) for o in want["options"]], ctx)
            self.assertEqual(got["correct"], want["correct"], ctx)
            self.assertEqual(got["why"], [as_tr(w) for w in want["why"]], ctx)
            self.assertEqual(len(got["steps"]), len(want["steps"]), ctx)
            for gs, ws in zip(got["steps"], want["steps"]):
                self.assertEqual(gs["text"], as_tr(ws["text"]), ctx)
                self.assertEqual(gs.get("math"), ws.get("math"), ctx)
            self.assertEqual(bool(got["image"]), bool(want["image"]), ctx)
            self.assertEqual(d["topics"][got["topic"]]["name"], as_tr(ORIGINAL["topics"][want["topic"]]["name"]), ctx)
            self.assertEqual(d["topics"][got["topic"]]["icon"], ORIGINAL["topics"][want["topic"]]["icon"], ctx)

    def test_image_is_served_from_media_and_copied(self):
        d = self.get().json()
        url = next(q["image"] for q in d["questions"] if q["image"])
        self.assertTrue(url.startswith(settings.MEDIA_URL + "tests/questions/"))
        self.assertTrue((Path(settings.MEDIA_ROOT) / url[len(settings.MEDIA_URL):]).is_file())

    def test_exactly_one_correct_option_each(self):
        for q in self.get().json()["questions"]:
            self.assertIsNotNone(q["correct"])
            self.assertIsNone(q["why"][q["correct"]])

    def test_post_and_missing(self):
        self.assertEqual(self.client.post(f"/api/exam/{self.exam.pk}/sample/").status_code, 405)
        self.assertEqual(self.get(999999).status_code, 404)
        self.assertEqual(self.client.get("/api/exam/abc/sample/").status_code, 404)

    def test_exam_without_sample_test_is_404(self):
        e = EntranceExam.objects.create(name="X", correct_points=1, penalty_points=0)
        self.assertEqual(self.get(e.pk).status_code, 404)

    def test_empty_translation_falls_back(self):
        q = SampleQuestion.objects.filter(sample_test__entrance_exam=self.exam).first()
        q.text_ru = ""
        q.save()
        d = self.get().json()
        self.assertTrue(d["questions"][0]["text"]["ru"])

    def test_no_internal_fields_leak(self):
        body = self.get().content.decode()
        for bad in ("created_at", "updated_at", "sample_test", "entrance_exam"):
            self.assertNotIn(bad, body)

    def test_html_in_text_is_data_not_markup_in_response(self):
        a = SampleAnswer.objects.filter(sample_question__sample_test__entrance_exam=self.exam).first()
        a.text_uz = "<script>alert(1)</script>"
        a.save()
        r = self.get()
        self.assertEqual(r["Content-Type"], "application/json")
        self.assertEqual(r["X-Content-Type-Options"], "nosniff")

    def test_pages_use_db_endpoint(self):
        for url in ("/exam-format.html", "/result.html"):
            html = self.client.get(url).content.decode()
            self.assertIn(f'data-url="/api/exam/{self.exam.pk}/sample/"', html)
            self.assertNotIn("sample-exam.json", html)

    def test_track_is_passed_to_result_link(self):
        t = make_site_data()["track"]
        self.exam.university_tracks.add(t)
        html = self.client.get(f"/exam-format.html?track={t.pk}").content.decode()
        self.assertIn(f"/result.html?track={t.pk}", html)
        self.assertEqual(self.client.get("/exam-format.html?track=zzz").status_code, 404)


class NoExamTests(TestCase):
    def test_pages_404_without_exam(self):
        self.assertEqual(self.client.get("/exam-format.html").status_code, 404)
        self.assertEqual(self.client.get("/result.html").status_code, 404)
