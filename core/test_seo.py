"""SEO: sitemap.xml, robots.txt, title/description, Open Graph, canonical, noindex."""

import html as htmllib
import re
import xml.etree.ElementTree as ET

from django.test import TestCase, override_settings

from core import seo
from core.models import Direction, EntranceExam, SampleTest, Subject, TopicMaterial, University, UniversityTrack

NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def meta(html, attr, name):
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)"', html)
    return htmllib.unescape(m.group(1)) if m else None


class SeoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.d = Direction.objects.create(name="Kiber", name_ru="Кибер", name_en="Cyber", icon="it",
                                         desc="<b>Long</b>   text\nabout it " + "word " * 80)
        cls.d2 = Direction.objects.create(name="Bos", name_ru="Пусто", name_en="Empty", icon="it")
        cls.u = University.objects.create(name="Alpha U", short_name="ALPHA", location="Tashkent", desc="About Alpha")
        cls.t = UniversityTrack.objects.create(university=cls.u, direction=cls.d, track_name="CS", bachelor_years=3,
                                               bg_img="tracks/backgrounds/a.jpg")
        cls.s = Subject.objects.create(name="Math", icon="calc")
        cls.s2 = Subject.objects.create(name="NoMat", icon="calc")
        TopicMaterial.objects.create(subject=cls.s, language="uz")
        exam = EntranceExam.objects.create(name="TIL", correct_points=1, penalty_points=0)
        SampleTest.objects.create(entrance_exam=exam, title="Sample")

    def test_sitemap(self):
        resp = self.client.get("/sitemap.xml")
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp["Content-Type"].startswith("application/xml"))
        locs = [e.text for e in ET.fromstring(resp.content).findall("s:url/s:loc", NS)]
        base = "http://testserver"
        for lang in ("uz", "ru", "en"):  # каждая страница есть на каждом языке
            for path in (f"/{lang}/", f"/{lang}/directions.html", f"/{lang}/universities.html", f"/{lang}/prep-course.html",
                         f"/{lang}/direction-detail.html?id={self.d.pk}", f"/{lang}/university-detail.html?id={self.u.pk}",
                         f"/{lang}/track-detail.html?id={self.t.pk}", f"/{lang}/subject-materials.html?subjectId={self.s.pk}"):
                self.assertIn(base + path, locs)
        self.assertEqual(len(locs), len(set(locs)))
        self.assertFalse([u for u in locs if "subjectId=%d" % self.s2.pk in u])  # без материалов
        self.assertFalse([u for u in locs if "exam" in u or "result" in u or "api" in u or "language" in u])
        self.assertIn("<lastmod>", resp.content.decode())

    @override_settings(SITE_URL="https://unigo.example")
    def test_site_url_setting(self):
        locs = [e.text for e in ET.fromstring(self.client.get("/sitemap.xml").content).findall("s:url/s:loc", NS)]
        self.assertTrue(all(u.startswith("https://unigo.example/") for u in locs))
        robots = self.client.get("/robots.txt").content.decode()
        self.assertIn("Sitemap: https://unigo.example/sitemap.xml", robots)
        html = self.client.get("/uz/directions.html").content.decode()
        self.assertEqual(meta(html, "property", "og:url"), "https://unigo.example/uz/directions.html")
        self.assertTrue(meta(html, "property", "og:image").startswith("https://unigo.example/static/images/og-default"))

    def test_robots(self):
        resp = self.client.get("/robots.txt")
        self.assertTrue(resp["Content-Type"].startswith("text/plain"))
        text = resp.content.decode()
        for p in ("/api/", "/uz/exam-format.html", "/uz/result.html", "/uz/exam-instructions.html", "/uz/subject-language.html"):
            self.assertIn(f"Disallow: {p}", text)
        self.assertIn("Sitemap: http://testserver/sitemap.xml", text)
        self.assertNotIn("admin", text.lower())  # секретный адрес админки не светим

    def test_static_page_meta_by_language(self):
        html = self.client.get("/uz/directions.html").content.decode()
        self.assertIn("<title", html)
        self.assertEqual(meta(html, "property", "og:title"), "UniGo — Yo'nalishlar")
        html = self.client.get("/ru/directions.html").content.decode()
        self.assertIn(">UniGo — Направления</title>", html)
        self.assertIn("Направления обучения", meta(html, "name", "description"))
        self.assertEqual(meta(html, "property", "og:locale"), "ru_RU")
        self.assertEqual(meta(html, "name", "twitter:card"), "summary_large_image")
        self.assertIn('<link rel="canonical" href="http://testserver/ru/directions.html">', html)
        self.assertIn('content="index, follow', html)

    def test_home_canonical(self):
        html = self.client.get("/uz/").content.decode()
        self.assertIn('<link rel="canonical" href="http://testserver/uz/">', html)
        html = self.client.get("/en/").content.decode()
        self.assertIn('<link rel="canonical" href="http://testserver/en/">', html)

    def test_detail_page_meta_from_db(self):
        html = self.client.get(f"/en/direction-detail.html?id={self.d.pk}").content.decode()
        self.assertIn(">UniGo — Cyber</title>", html)
        desc = meta(html, "name", "description")
        self.assertLessEqual(len(desc), seo.DESCRIPTION_MAX)
        self.assertTrue(desc.endswith("…"))
        self.assertNotIn("<b>", desc)
        self.assertNotIn("\n", desc)
        self.assertEqual(meta(html, "property", "og:description"), desc)
        self.assertIn(f'href="http://testserver/en/direction-detail.html?id={self.d.pk}"', html)

    def test_description_fallback_to_template(self):
        html = self.client.get(f"/en/direction-detail.html?id={self.d2.pk}").content.decode()
        self.assertIn("Empty: study programs", meta(html, "name", "description"))

    def test_track_and_university(self):
        html = self.client.get(f"/uz/track-detail.html?id={self.t.pk}").content.decode()
        self.assertIn(">UniGo — Alpha U · CS</title>", html)
        self.assertEqual(meta(html, "property", "og:image"), "http://testserver/media/tracks/backgrounds/a.jpg")
        html = self.client.get(f"/uz/university-detail.html?id={self.u.pk}").content.decode()
        self.assertEqual(meta(html, "name", "description"), "About Alpha")
        self.assertTrue(meta(html, "property", "og:image").endswith("/static/images/og-default.png"))  # нет фото

    def test_noindex_pages(self):
        for url in ("/uz/exam-instructions.html", "/uz/exam-format.html", "/uz/result.html",
                    f"/uz/subject-language.html?subjectId={self.s.pk}", f"/uz/subject-materials.html?subjectId={self.s2.pk}"):
            html = self.client.get(url).content.decode()
            self.assertIn('<meta name="robots" content="noindex, nofollow">', html, url)
        html = self.client.get(f"/uz/subject-materials.html?subjectId={self.s.pk}").content.decode()
        self.assertIn('content="index, follow', html)

    def test_markup_is_escaped(self):
        u = University.objects.create(name='X "<i>"', location="L", desc='say "hi" <script>1</script>')
        html = self.client.get(f"/uz/university-detail.html?id={u.pk}").content.decode()
        self.assertNotIn("<script>1", html)
        self.assertIn('content="say &quot;hi&quot; 1"', html)

    def test_x_robots_tag(self):
        self.assertEqual(self.client.get("/api/exam/999/sample/")["X-Robots-Tag"], "noindex, nofollow")  # 404
        self.assertEqual(self.client.get("/uz/direction-detail.html?id=0")["X-Robots-Tag"], "noindex, nofollow")
        self.assertNotIn("X-Robots-Tag", self.client.get("/uz/directions.html"))

    def test_clean_text(self):
        self.assertEqual(seo.clean_text("  a \n <p>b</p> "), "a b")
        self.assertEqual(seo.clean_text(None), "")
        self.assertLessEqual(len(seo.clean_text("x" * 500)), 160)
