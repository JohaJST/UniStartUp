"""Страницы предмета: выбор языка и материалы из БД."""

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from core.models import (Direction, Instruction, Subject, TopicMaterial, TrackSubject, University, UniversityTrack)


class SubjectPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        d = Direction.objects.create(name="D")
        u = University.objects.create(name="Uni", short_name="UNI", location="L")
        cls.t = UniversityTrack.objects.create(university=u, direction=d, track_name="Track", bachelor_years=4, bg_img="x.jpg")
        cls.s = Subject.objects.create(name="Math <b>", name_ru="Математика", icon="calc")
        cls.empty = Subject.objects.create(name="Empty", icon="atom")
        TrackSubject.objects.create(university_track=cls.t, subject=cls.s, target_level="Level X", goal_chip="G", avg_completion_time="3 oy")
        for lang, vid in (("uz", "https://youtu.be/uzuz"), ("ru", "https://youtu.be/ruru")):
            m = TopicMaterial.objects.create(subject=cls.s, language=lang, youtube_url=vid, video_count=42,
                                             video_desc=f"desc-{lang}", pdf_desc="pdf <i>d</i>",
                                             book_url="https://books.example/b.pdf")
            Instruction.objects.create(topic_material=m, title=f"Step-{lang}-1", desc="d1", num=1)
            Instruction.objects.create(topic_material=m, title=f"Step-{lang}-2", num=2)

    def q(self, subject=None, track=True):
        subject = subject or self.s
        return f"?subjectId={subject.pk}" + (f"&track={self.t.pk}" if track else "")

    def test_language_page(self):
        html = self.client.get("/subject-language.html" + self.q()).content.decode()
        self.assertIn('id="langForm"', html)
        self.assertIn(f"/subject-materials.html?subjectId={self.s.pk}&amp;track={self.t.pk}", html)
        self.assertIn("Math &lt;b&gt;", html)               # название предмета экранировано
        self.assertNotIn("SQL_DB", html)

    def test_language_page_without_track(self):
        html = self.client.get("/subject-language.html" + self.q(track=False)).content.decode()
        self.assertNotIn("track=", html.split('data-next="')[1].split('"')[0])

    def test_materials_default_to_ui_language(self):
        self.client.cookies["qb_lang"] = "ru"
        html = self.client.get("/subject-materials.html" + self.q()).content.decode()
        self.assertIn("https://youtu.be/ruru", html)
        self.assertIn("Step-ru-1", html)
        self.assertIn("Level X", html)                       # цель программы
        self.assertIn("Математика", html)

    def test_materials_language_cookie_wins(self):
        self.client.cookies["qb_lang"] = "ru"
        self.client.cookies["qb_matlang"] = "uz"
        html = self.client.get("/subject-materials.html" + self.q()).content.decode()
        self.assertIn("https://youtu.be/uzuz", html)
        self.assertIn("Step-uz-2", html)

    def test_material_language_fallback(self):
        self.client.cookies["qb_matlang"] = "en"            # английского материала нет
        self.client.cookies["qb_lang"] = "ru"
        self.assertIn("https://youtu.be/ruru", self.client.get("/subject-materials.html" + self.q()).content.decode())

    def test_bad_matlang_cookie_ignored(self):
        self.client.cookies["qb_matlang"] = "xx<script>"
        self.assertEqual(self.client.get("/subject-materials.html" + self.q()).status_code, 200)

    def test_escaping_and_links(self):
        html = self.client.get("/subject-materials.html" + self.q()).content.decode()
        self.assertIn("pdf &lt;i&gt;d&lt;/i&gt;", html)
        self.assertIn('href="https://books.example/b.pdf"', html)
        self.assertIn('data-i18n-args=\'{"n": 42}\'', html)

    def test_unsafe_links_dropped(self):
        TopicMaterial.objects.filter(subject=self.s, language="uz").update(youtube_url="javascript:alert(1)", book_url="data:text/html,x")
        self.client.cookies["qb_matlang"] = "uz"
        html = self.client.get("/subject-materials.html" + self.q()).content.decode()
        self.assertNotIn("javascript:", html)
        self.assertNotIn("data:text/html", html)
        self.assertNotIn('id="matVideoLink"', html)
        self.assertNotIn('id="matPdfLink"', html)

    def test_uploaded_pdf_is_preferred(self):
        m = TopicMaterial.objects.get(subject=self.s, language="uz")
        m.book_pdf.save("b.pdf", SimpleUploadedFile("b.pdf", b"%PDF-1.4 " + b"x" * 2048), save=True)
        self.addCleanup(m.book_pdf.delete, save=False)
        self.client.cookies["qb_matlang"] = "uz"
        html = self.client.get("/subject-materials.html" + self.q()).content.decode()
        self.assertIn("/media/materials/books/b", html)
        self.assertIn("MB", html)

    def test_subject_without_materials(self):
        r = self.client.get("/subject-materials.html" + self.q(self.empty))
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('data-i18n="p5_empty"', html)
        self.assertNotIn('id="matVideoLink"', html)
        self.assertNotIn('id="stepperContainer"', html)

    def test_bad_ids_404(self):
        for page in ("subject-language", "subject-materials"):
            for q in ("", "?subjectId=abc", "?subjectId=0", "?subjectId=99999", f"?subjectId={self.s.pk}&track=abc",
                      f"?subjectId={self.s.pk}&track=99999", "?subjectId=1%27"):
                self.assertEqual(self.client.get(f"/{page}.html{q}").status_code, 404, page + q)

    def test_track_link_in_chain(self):
        html = self.client.get("/subject-materials.html" + self.q()).content.decode()
        self.assertIn(f"/track-detail.html?id={self.t.pk}", html)
        self.assertIn(f"/subject-language.html?subjectId={self.s.pk}&amp;track={self.t.pk}", html)
