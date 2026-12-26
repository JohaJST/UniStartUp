"""Пробный экзамен из БД: JSON /api/exam/<id>/sample/ совпадает со static/data/sample-exam.json."""

import json
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

from core.models import EntranceExam, SampleAnswer, SampleQuestion, SampleTest
from core.testing_data import make_site_data

ORIGINAL = json.loads((Path(settings.BASE_DIR) / "core/seed/sample-exam.json").read_text(encoding="utf-8"))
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
        self.assertEqual({**d["config"], "total_questions": ORIGINAL["config"]["total_questions"]}, {**ORIGINAL["config"], "points_skip": 0})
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

    def test_no_padding_total_equals_real_question_count(self):
        """total_questions в JSON и число вопросов на инструкции = реальное число вопросов, без повторов."""
        self.exam.total_questions = 40
        self.exam.save()
        d = self.get().json()
        real = SampleQuestion.objects.filter(sample_test__entrance_exam=self.exam).count()
        self.assertEqual(d["config"]["total_questions"], real)
        self.assertEqual(len(d["questions"]), real)
        self.assertEqual(len({q["id"] for q in d["questions"]}), real)
        html = self.client.get("/uz/exam-instructions.html").content.decode()
        self.assertIn(f'id="eiCount">{real}<', html)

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
        for url in ("/uz/exam-format.html", "/uz/result.html"):
            html = self.client.get(url).content.decode()
            self.assertIn(f'data-url="/api/exam/{self.exam.pk}/sample/"', html)
            self.assertNotIn("sample-exam.json", html)

    def test_track_is_passed_to_result_link(self):
        t = make_site_data()["track"]
        self.exam.university_tracks.add(t)
        html = self.client.get(f"/uz/exam-format.html?track={t.pk}").content.decode()
        self.assertIn(f"/uz/result.html?track={t.pk}", html)
        self.assertEqual(self.client.get("/uz/exam-format.html?track=zzz").status_code, 404)


class NoExamTests(TestCase):
    def test_pages_404_without_exam(self):
        self.assertEqual(self.client.get("/uz/exam-format.html").status_code, 404)
        self.assertEqual(self.client.get("/uz/result.html").status_code, 404)


class SampleExamAdminEditsTests(TestCase):
    """Правки в админке живут в БД: порядок вопросов, защита от повторного seed, привязка к программам."""

    def setUp(self):
        call_command("load_unigo_seed", "--skip-media", verbosity=0)
        self.exam = EntranceExam.objects.get(sample_tests__isnull=False)

    def ids(self):
        return [q["id"] for q in self.client.get(f"/api/exam/{self.exam.pk}/sample/").json()["questions"]]

    def test_question_order_field_changes_output(self):
        before = self.ids()
        first = SampleQuestion.objects.get(pk=before[0])
        first.order = 99
        first.save()
        self.assertEqual(self.ids(), before[1:] + [before[0]])

    def test_reseed_keeps_admin_edits(self):
        q = SampleQuestion.objects.order_by("order").first()
        q.text_en = "Edited in admin"
        q.save()
        SampleAnswer.objects.filter(sample_question=q).first().delete()
        tracks = list(self.exam.university_tracks.all()[:2])
        self.exam.university_tracks.set(tracks)
        n_questions, n_answers = SampleQuestion.objects.count(), SampleAnswer.objects.count()

        call_command("load_unigo_seed", "--skip-media", verbosity=0)

        self.assertEqual(SampleQuestion.objects.count(), n_questions)
        self.assertEqual(SampleAnswer.objects.count(), n_answers)
        q.refresh_from_db()
        self.assertEqual(q.text_en, "Edited in admin")
        self.assertEqual(self.exam.university_tracks.count(), 2)

    def test_overwrite_flag_restores_seed(self):
        q = SampleQuestion.objects.order_by("order").first()
        original = q.text_en
        q.text_en = "Edited in admin"
        q.save()
        call_command("load_unigo_seed", "--skip-media", "--overwrite-exam", verbosity=0)
        q.refresh_from_db()
        self.assertEqual(q.text_en, original)
        self.assertEqual(SampleQuestion.objects.count(), 6)

    def test_renamed_question_is_not_duplicated_after_overwrite(self):
        q = SampleQuestion.objects.order_by("order").first()
        q.text_en = "Renamed"
        q.save()
        call_command("load_unigo_seed", "--skip-media", "--overwrite-exam", verbosity=0)
        self.assertEqual(SampleQuestion.objects.count(), 6)

    def test_exam_for_track_is_taken_from_db(self):
        track = self.exam.university_tracks.first()
        r = self.client.get(f"/uz/exam-format.html?track={track.pk}")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, f"/api/exam/{self.exam.pk}/sample/")


class PrepLandingFromDbTests(TestCase):
    """Лендинг prep-курса: макет sample test и карточки вузов берут данные из БД."""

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

    def test_demo_uses_real_sample_test(self):
        exam = EntranceExam.objects.filter(sample_tests__isnull=False).order_by("pk").first()
        html = self.client.get("/prep-course.html").content.decode()
        self.assertIn('data-demo="1"', html)
        self.assertIn(f'data-url="/api/exam/{exam.pk}/sample/"', html)
        self.assertIn("vendor/katex/katex.min.js", html)
        total = SampleTest.objects.filter(entrance_exam=exam).first().questions.count()
        self.assertIn(f'"total":{total}', html)

    def test_uni_cards_list_real_programs(self):
        from core.models import University
        html = self.client.get("/prep-course.html").content.decode()
        for code in ("WIUT", "INHA", "TTPU"):
            u = University.objects.filter(short_name=code).first()
            if u is None:
                continue
            self.assertIn(f"?id={u.pk}", html)
            for t in u.tracks.all():
                self.assertIn(t.track_name.replace("&", "&amp;"), html)

    def test_no_demo_without_sample_test(self):
        SampleTest.objects.all().delete()
        html = self.client.get("/prep-course.html").content.decode()
        self.assertNotIn('data-demo="1"', html)
        self.assertNotIn("katex.min.js", html)
        self.assertIn('id="lpMock"', html)  # статичный макет остаётся
