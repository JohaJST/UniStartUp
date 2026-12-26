"""Поиск: нормализация, поиск в админке по всем языкам, строки поиска в списках сайта."""

import re

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.utils import translation

from core.models import Direction, DirectionJob, Faculty, University, UniversityTrack
from core.search import expand_search_fields, normalize


class NormalizeTests(SimpleTestCase):
    def test_case_yo_apostrophes_spaces(self):
        self.assertEqual(normalize("  ЁЛКА   Ёж "), "елка еж")
        for variant in ("O'zbekiston", "O‘zbekiston", "Oʻzbekiston", "O’zbekiston", "o`zbekiston"):
            self.assertEqual(normalize(variant), "ozbekiston")
        self.assertEqual(normalize(None), "")

    def test_expand_translated_and_related_fields(self):
        fields = expand_search_fields(UniversityTrack, ("track_name", "university__name", "university__short_name"))
        self.assertIn("track_name_ru", fields)
        self.assertIn("university__name_en", fields)
        self.assertIn("university__short_name", fields)  # не переводится
        self.assertIn("jobs__name_uz", expand_search_fields(Direction, ("jobs__name",)))


class AdminSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        translation.activate("uz")  # язык мог остаться от соседних тестов; name= пишется в текущий язык
        cls.admin = get_user_model().objects.create_superuser("root", "r@example.com", "pw")
        cls.d = Direction.objects.create(name="Kiberxavfsizlik", name_ru="Кибербезопасность", name_en="Cybersecurity",
                                         category="aniq", icon="it")
        DirectionJob.objects.create(direction=cls.d, name="Tahlilchi", name_ru="Аналитик", name_en="Analyst")
        cls.d2 = Direction.objects.create(name="Tibbiyot", category="tibbiyot", icon="medicine")
        cls.u = University.objects.create(name="O'zbekiston universiteti", name_ru="Университет Ёлка",
                                          name_en="Uzbek University", short_name="UZU", location="X",
                                          website_url="https://a.example")
        UniversityTrack.objects.create(university=cls.u, direction=cls.d, track_name="Dasturlash", track_name_ru="Программирование",
                                       bachelor_years=4, bg_img="x.jpg")

    def setUp(self):
        self.client.force_login(self.admin)

    def found(self, url, q):
        r = self.client.get(url, {"q": q})
        self.assertEqual(r.status_code, 200)
        return set(map(int, re.findall(r'name="_selected_action" value="(\d+)"', r.content.decode())))

    def test_direction_any_language_any_case(self):
        url = "/admin/core/direction/"
        for q in ("кибер", "КИБЕРБЕЗОПАСНОСТЬ", "cybersec", "kiberxav", "CYBER"):
            self.assertEqual(self.found(url, q), {self.d.pk}, q)
        self.assertEqual(self.found(url, "tibbiy"), {self.d2.pk})
        self.assertEqual(self.found(url, "нет такого"), set())

    def test_direction_found_by_job_in_other_language_once(self):
        self.assertEqual(self.found("/admin/core/direction/", "аналитик"), {self.d.pk})
        self.assertEqual(self.found("/admin/core/direction/", "analyst"), {self.d.pk})

    def test_yo_and_apostrophes(self):
        url = "/admin/core/university/"
        for q in ("елка", "ЁЛКА", "o‘zbekiston", "oʻzbekiston", "ozbekiston", "o'zbek"):
            self.assertEqual(self.found(url, q), {self.u.pk}, q)

    def test_multiple_words_any_order_across_fields(self):
        url = "/admin/core/universitytrack/"
        self.assertEqual(len(self.found(url, "программирование елка")), 1)
        self.assertEqual(len(self.found(url, "uzu dasturlash")), 1)
        self.assertEqual(len(self.found(url, "uzu medicine")), 0)

    def test_autocomplete_uses_same_search(self):
        r = self.client.get("/admin/autocomplete/", {
            "term": "кибер", "app_label": "core", "model_name": "universitytrack", "field_name": "direction"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual([x["id"] for x in r.json()["results"]], [str(self.d.pk)])


class ListSearchTextTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        translation.activate("uz")  # язык мог остаться от соседних тестов; name= пишется в текущий язык
        cls.d = Direction.objects.create(name="Kiberxavfsizlik", name_ru="Кибербезопасность", short_desc="Slogan",
                                         category="aniq", icon="it")
        DirectionJob.objects.create(direction=cls.d, name="Tahlilchi", name_ru="Аналитик")
        cls.u = University.objects.create(name="O'zbek", name_ru="Ёлка", short_name="UZ", location="Toshkent",
                                          location_ru="Ташкент", website_url="https://a.example")
        f = Faculty.objects.create(university=cls.u, name="Fakultet", name_ru="Факультет")
        UniversityTrack.objects.create(university=cls.u, direction=cls.d, faculty=f, track_name="Dastur",
                                       bachelor_years=4, bg_img="x.jpg")

    def blob(self, url, pattern):
        return re.search(pattern, self.client.get(url).content.decode()).group(1)

    def test_directions_blob_normalized_with_jobs(self):
        b = self.blob("/uz/directions.html", r'data-cat="aniq" data-search="([^"]*)"')
        for w in ("кибербезопасность", "аналитик", "slogan"):
            self.assertIn(w, b)

    def test_universities_blob_has_all_languages_and_normalized(self):
        b = self.blob("/uz/universities.html", r'<article[^>]*data-search="([^"]*)"')
        for w in ("елка", "ozbek", "ташкент", "toshkent", "uz"):
            self.assertIn(w, b)

    def test_programs_blob_has_direction_faculty_university(self):
        b = self.blob(f"/uz/direction-detail.html?id={self.d.pk}", r'data-search="([^"]*)" data-href')
        for w in ("dastur", "елка", "факультет", "кибербезопасность"):
            self.assertIn(w, b)

    def test_search_blob_in_list_queries_stays_flat(self):
        with self.assertNumQueries(2):
            self.client.get("/uz/directions.html")
