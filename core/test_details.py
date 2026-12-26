"""Детальные страницы направления, вуза и программы: данные из БД, 404 на плохой id, безопасность."""

import re

from django.test import TestCase

from core.models import Direction, DirectionJob, EntranceExam, Subject, TrackSubject, University, UniversityTrack


class DetailPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.d = Direction.objects.create(name="Kiber", name_ru="Кибер", name_en="Cyber", icon="it", desc="Desc <b>x</b>")
        DirectionJob.objects.create(direction=cls.d, name="Analyst", order=1)
        cls.u = University.objects.create(name="Alpha U", short_name="ALPHA", location="Tashkent", phone="+998 71 246 70 82",
                                          website_url="https://www.alpha.example/", students_count=1525, desc="About")
        cls.u2 = University.objects.create(name="Beta U", short_name="BETA", location="X", website_url="javascript:alert(1)")
        cls.t1 = UniversityTrack.objects.create(university=cls.u, direction=cls.d, track_name="CS", desc="Prog desc",
                                                foundation_years=1, bachelor_years=3, bg_img="tracks/backgrounds/a.jpg")
        cls.t2 = UniversityTrack.objects.create(university=cls.u2, direction=cls.d, track_name="SE",
                                                foundation_years=0, bachelor_years=4, bg_img="tracks/backgrounds/a.jpg")
        exam = EntranceExam.objects.create(name="TIL", correct_points=1, penalty_points=0)
        exam.university_tracks.add(cls.t1)
        s = Subject.objects.create(name="Math", icon="calc")
        TrackSubject.objects.create(university_track=cls.t1, subject=s, target_level="High", goal_chip="80%", order=1)

    def test_direction_page(self):
        html = self.client.get(f"/direction-detail.html?id={self.d.pk}").content.decode()
        self.assertIn("<h1", html)
        self.assertIn("Analyst", html)
        self.assertIn('data-count="2"', html)           # 2 программы
        self.assertEqual(html.count('class="prog-card"'), 2)
        self.assertIn("ALPHA (1)", html)
        self.assertIn(f'?id={self.t1.pk}"', html)
        self.assertNotIn("Desc <b>x</b>", html)         # экранируется
        self.assertIn("Desc &lt;b&gt;x&lt;/b&gt;", html)
        self.assertNotIn("SQL_DB", html)

    def test_direction_page_language(self):
        self.client.cookies["qb_lang"] = "ru"
        html = self.client.get(f"/direction-detail.html?id={self.d.pk}").content.decode()
        self.assertIn(">Кибер</h1>", html)

    def test_university_page(self):
        html = self.client.get(f"/university-detail.html?id={self.u.pk}").content.decode()
        self.assertIn("Alpha U", html)
        self.assertIn('href="tel:+998712467082"', html)
        self.assertIn('href="https://www.alpha.example/"', html)
        self.assertIn(">alpha.example<", html)
        self.assertIn('data-count="1525"', html)
        self.assertIn("TIL", html)                       # экзамен показан у программы с экзаменом
        self.assertEqual(html.count('class="horiz-card uni-prog"'), 1)

    def test_university_without_exam_or_site(self):
        html = self.client.get(f"/university-detail.html?id={self.u2.pk}").content.decode()
        self.assertNotIn("javascript:", html)
        self.assertNotIn('class="uni-exam"', html)       # у программы нет экзамена — строки нет
        self.assertNotIn("data-count=\"None\"", html)

    def test_track_page_with_foundation(self):
        html = self.client.get(f"/track-detail.html?id={self.t1.pk}").content.decode()
        self.assertIn(">1+3<", html)
        self.assertIn('class="seg f"', html)
        self.assertIn("Prog desc", html)
        self.assertIn("High", html)                      # предмет программы
        self.assertIn(f"track={self.t1.pk}", html)       # id программы идёт дальше по цепочке
        self.assertIn(f"/exam-instructions.html?track={self.t1.pk}", html)

    def test_track_page_without_foundation(self):
        html = self.client.get(f"/track-detail.html?id={self.t2.pk}").content.decode()
        self.assertNotIn('class="seg f"', html)
        self.assertNotIn("Foundation", html)
        self.assertNotIn('id="trackSubjectsList"', html)  # предметов нет — блок скрыт
        self.assertNotIn("javascript:", html)
        self.assertIn("Beta U", html)

    def test_bad_ids_are_404(self):
        for page in ("direction", "university", "track"):
            base = f"/{page}-detail.html"
            for q in ("", "?id=", "?id=abc", "?id=-1", "?id=0", "?id=999999", "?id=1.5", "?id=99999999999999",
                      "?id=1%27%20OR%201=1", "?id=%D9%A1"):
                self.assertEqual(self.client.get(base + q).status_code, 404, base + q)

    def test_hero_style_cannot_break_out(self):
        self.t1.bg_img.name = "tracks/backgrounds/a');background:url(//evil.example/x.png);('.jpg"
        self.t1.save()
        html = self.client.get(f"/track-detail.html?id={self.t1.pk}").content.decode()
        style = re.search(r'id="trkHero" style="([^"]*)"', html).group(1)
        self.assertNotIn("');", style)       # кавычка и скобка из имени файла экранированы
        self.assertIn("%27", style)
