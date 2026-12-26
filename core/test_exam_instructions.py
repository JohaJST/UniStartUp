"""Страница инструкции к пробному экзамену: параметры из EntranceExam."""

from decimal import Decimal

from django.test import TestCase

from core.models import Direction, EntranceExam, University, UniversityTrack


class ExamInstructionsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        d = Direction.objects.create(name="D")
        u = University.objects.create(name="U", location="L")
        mk = lambda n: UniversityTrack.objects.create(university=u, direction=d, track_name=n, bachelor_years=4, bg_img="x.jpg")
        cls.t_exam, cls.t_other = mk("With exam"), mk("No exam")
        cls.e1 = EntranceExam.objects.create(name="TIL", correct_points=Decimal("1"), penalty_points=Decimal("0.25"),
                                             duration_minutes=90, total_questions=40)
        cls.e1.university_tracks.add(cls.t_exam)
        cls.e2 = EntranceExam.objects.create(name="Other", correct_points=Decimal("2"), penalty_points=Decimal("0.5"),
                                             duration_minutes=30, total_questions=10)

    def get(self, q=""):
        return self.client.get("/uz/exam-instructions.html" + q)

    def test_values_come_from_exam_of_track(self):
        html = self.get(f"?track={self.t_exam.pk}").content.decode()
        self.assertIn('id="eiCount">40<', html)
        self.assertIn('id="eiMinutes">90<', html)
        self.assertIn("+1<", html)
        self.assertIn("−0.25<", html)
        self.assertIn('{"n": "0.25"}', html)
        self.assertIn("With exam", html)                       # хлебная крошка программы
        self.assertIn(f"/uz/exam-format.html?track={self.t_exam.pk}", html)
        self.assertIn(f"/uz/track-detail.html?id={self.t_exam.pk}", html)

    def test_without_track_uses_default_exam(self):
        html = self.get().content.decode()
        self.assertIn('id="eiCount">40<', html)   # первый экзамен по порядку
        self.assertIn(f"/uz/directions.html", html)
        self.assertNotIn("?track=", html.split('id="eiStart"')[1][:200])

    def test_track_without_exam_falls_back(self):
        self.assertEqual(self.get(f"?track={self.t_other.pk}").status_code, 200)

    def test_bad_track_is_404(self):
        for q in ("?track=abc", "?track=0", "?track=99999", "?track="):
            self.assertEqual(self.get(q).status_code, 404, q)

    def test_no_exams_in_db(self):
        EntranceExam.objects.all().delete()
        r = self.get()
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('id="eiCount"', r.content.decode())

    def test_page_does_not_use_mock_db(self):
        self.assertNotIn("SQL_DB", self.get().content.decode())
