"""Списки направлений и вузов, главная: данные приходят из БД."""

import re

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from core import ui
from core.models import Direction, Faculty, University, UniversityTrack


def make_track(uni, direction, name="Prog", faculty=None):
    return UniversityTrack.objects.create(
        university=uni, direction=direction, faculty=faculty, track_name=name,
        bachelor_years=4, bg_img="tracks/backgrounds/x.jpg",
    )


class ListPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.d1 = Direction.objects.create(name="Kiberxavfsizlik", name_ru="Кибербезопасность", name_en="Cybersecurity",
                                          category="aniq", icon="it", short_desc="Slogan")
        cls.d2 = Direction.objects.create(name="Tibbiyot", category="tibbiyot", icon="medicine")
        cls.d3 = Direction.objects.create(name="Bo'sh", category="texnik", icon="engineering")
        cls.u1 = University.objects.create(name="Alpha University", short_name="ALPHA", country="Italiya",
                                           country_ru="Италия", country_en="Italy", location="X",
                                           website_url="https://alpha.example")
        cls.u2 = University.objects.create(name="Beta", short_name="BETA", location="Y",
                                           website_url="javascript:alert(1)")
        f = Faculty.objects.create(university=cls.u1, name="F1")
        make_track(cls.u1, cls.d1, "A", f)
        make_track(cls.u1, cls.d1, "B", f)
        make_track(cls.u2, cls.d1, "C")
        make_track(cls.u2, cls.d2, "D")

    def test_directions_counts_come_from_db(self):
        r = self.client.get("/directions.html")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertEqual(html.count('class="dir-row"'), 3)
        # Кибербезопасность: 2 вуза, 3 программы -> считаются по БД, а не вписаны руками
        row = re.search(r'<tr class="dir-row"[^>]*data-cat="aniq".*?</tr>', html, re.S).group(0)
        self.assertIn('{"n": 2}', row)
        row_empty = re.search(r'<tr class="dir-row"[^>]*data-cat="texnik".*?</tr>', html, re.S).group(0)
        self.assertIn('{"n": 0}', row_empty)
        self.assertIn('data-i18n-args=\'{"n": 3}\'', html)  # «Всего»

    def test_directions_search_text_has_all_languages(self):
        html = self.client.get("/directions.html").content.decode()
        m = re.search(r'data-cat="aniq" data-search="([^"]*)"', html)
        for word in ("kiberxavfsizlik", "кибербезопасность", "cybersecurity"):
            self.assertIn(word, m.group(1))

    def test_directions_use_current_language(self):
        self.client.cookies["qb_lang"] = "ru"
        html = self.client.get("/directions.html").content.decode()
        self.assertIn(">Кибербезопасность</a>", html)
        self.client.cookies["qb_lang"] = "uz"
        self.assertIn(">Kiberxavfsizlik</a>", self.client.get("/directions.html").content.decode())

    def test_directions_escape_html(self):
        Direction.objects.create(name='<script>alert(1)</script>', short_desc='"><img src=x onerror=alert(1)>')
        html = self.client.get("/directions.html").content.decode()
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertNotIn("<img src=x", html)
        self.assertIn("&lt;script&gt;", html)

    def test_directions_empty_db(self):
        UniversityTrack.objects.all().delete()
        Direction.objects.all().delete()
        r = self.client.get("/directions.html")
        self.assertEqual(r.status_code, 200)

    def test_universities_counts_and_links(self):
        html = self.client.get("/universities.html").content.decode()
        alpha = re.search(r'<article[^>]*data-search="alpha[^"]*".*?</article>', html, re.S).group(0)
        self.assertIn('data-i18n="p2b_faculties_count" data-i18n-args=\'{"n": 1}\'', alpha)
        self.assertIn('data-i18n="p2b_directions_count" data-i18n-args=\'{"n": 1}\'', alpha)
        self.assertIn('href="https://alpha.example"', alpha)
        beta = re.search(r'<article[^>]*data-search="beta[^"]*".*?</article>', html, re.S).group(0)
        self.assertNotIn("javascript:", html)            # небезопасная ссылка не попала в href
        self.assertNotIn("p2b_faculties_count", beta)    # 0 факультетов — бейдж не показываем
        self.assertIn('data-i18n-args=\'{"n": 2}\'', beta)

    def test_universities_search_includes_country_translations(self):
        html = self.client.get("/universities.html").content.decode()
        s = re.search(r'data-search="(alpha[^"]*)"', html).group(1)
        for word in ("italiya", "италия", "italy"):
            self.assertIn(word, s)

    def test_university_logo_or_monogram(self):
        self.u1.logo.save("alpha.png", SimpleUploadedFile("alpha.png", b"x"), save=True)
        self.addCleanup(self.u1.logo.delete, save=False)
        html = self.client.get("/universities.html").content.decode()
        self.assertIn('class="ug-mark has-logo"', html)
        self.assertRegex(html, r'<img src="/media/universities/logos/alpha[^"]*\.png"')
        self.assertIn(">BETA</span>", html)   # без логотипа — монограмма

    def test_home_counts_from_db(self):
        html = self.client.get("/").content.decode()
        self.assertIn('data-i18n="home_dir_meta" data-i18n-args=\'{"n": 3}\'', html)
        self.assertIn('data-i18n="home_uni_meta" data-i18n-args=\'{"n": 2}\'', html)
        self.assertNotIn("id=muhandislik", html)

    def test_pages_do_not_use_mock_db(self):
        for url in ("/", "/directions.html", "/universities.html"):
            self.assertNotIn("SQL_DB", self.client.get(url).content.decode(), url)


class UiHelpersTests(TestCase):
    def test_safe_url(self):
        self.assertEqual(ui.safe_url("https://a.uz"), "https://a.uz")
        for bad in ("javascript:alert(1)", "data:text/html,x", "//evil.com", "ftp://x.y", "", None):
            self.assertEqual(ui.safe_url(bad), "")

    def test_every_icon_has_color_and_svg(self):
        from core.models import Direction
        for value, _ in Direction.Icon.choices:
            self.assertIn(value, ui.ICON_COLORS)


class DirectionJobsListTests(TestCase):
    """Профессии направления на странице направлений: первые три чипом, остальные в «+N»."""

    @classmethod
    def setUpTestData(cls):
        from core.models import DirectionJob
        cls.many = Direction.objects.create(name="Many", category="aniq", icon="it")
        for i in range(5):
            DirectionJob.objects.create(direction=cls.many, name=f"Job{i}", name_ru=f"Работа{i}", order=i)
        cls.none = Direction.objects.create(name="NoJobs", category="texnik", icon="engineering")

    def html(self):
        return self.client.get("/directions.html").content.decode()

    def test_limit_and_more_chip(self):
        row = self.html().split(f"?id={self.many.pk}", 1)[1].split("</tr>", 1)[0]
        shown = re.findall(r'<li class="job-chip" title="([^"]+)"', row)
        self.assertEqual(shown, ["Job0", "Job1", "Job2"])
        self.assertIn(">+2</li>", row)
        self.assertIn('title="Job3, Job4"', row)

    def test_direction_without_jobs_shows_dash(self):
        row = self.html().split(f"?id={self.none.pk}", 1)[1].split("</tr>", 1)[0]
        self.assertIn("job-none", row)
        self.assertNotIn("job-chip", row)

    def test_jobs_are_searchable_in_all_languages(self):
        html = self.html()
        self.assertRegex(html, r'data-search="[^"]*работа4[^"]*"')
        self.assertRegex(html, r'data-search="[^"]*job4[^"]*"')

    def test_no_n_plus_one_queries(self):
        with self.assertNumQueries(2):
            self.client.get("/directions.html")

    def test_footer_has_no_dead_materials_link(self):
        self.assertNotIn('href="/subject-materials.html"', self.html())
