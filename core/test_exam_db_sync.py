"""Админка влияет на сайт: правка EntranceExam / ExamSubjectRule / SampleTest меняет страницы и API экзамена."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import translation

from core.models import (EntranceExam, ExamSubjectRule, SampleAnswer, SampleQuestion, SampleTest, Subject,
                         UniversityTrack)
from core.testing_data import make_site_data


class ExamDbSyncTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.d = make_site_data()
        cls.exam, cls.track = cls.d["exam"], cls.d["track"]
        cls.math = Subject.objects.create(name="Math")
        cls.eng = Subject.objects.create(name="English")
        ExamSubjectRule.objects.create(entrance_exam=cls.exam, subject=cls.math, questions_count=25)
        ExamSubjectRule.objects.create(entrance_exam=cls.exam, subject=cls.eng, questions_count=15)

    def page(self, q=""):
        return self.client.get(f"/exam-instructions.html?track={self.track.pk}{q}").content.decode()

    def api(self):
        return self.client.get(f"/api/exam/{self.exam.pk}/sample/").json()

    def test_instructions_show_name_desc_and_test(self):
        self.exam.name_uz, self.exam.desc_uz = "TIL imtihon", "Imtihon haqida"
        self.exam.save()
        t = SampleTest.objects.get(entrance_exam=self.exam)
        t.title_uz, t.desc_uz = "Sinov", "Sinov tavsifi"
        t.save()
        html = self.page()
        for s in ("TIL imtihon", "Imtihon haqida", "Sinov", "Sinov tavsifi"):
            self.assertIn(s, html)

    def test_translated_name_and_title_follow_language(self):
        self.exam.name_ru, self.exam.name_uz = "Экзамен", "Imtihon"
        self.exam.save()
        with translation.override("ru"):
            self.client.cookies["qb_lang"] = "ru"
            self.assertIn("Экзамен", self.page())

    def test_subject_rules_block_from_db(self):
        html = self.page()
        self.assertIn('id="eiSubjects"', html)
        self.assertIn("<span>Math</span><b>25</b>", html)
        self.assertIn("<span>English</span><b>15</b>", html)
        self.assertIn("<b>40</b>", html)
        ExamSubjectRule.objects.filter(subject=self.eng).update(questions_count=7)
        self.assertIn("<span>English</span><b>7</b>", self.page())
        ExamSubjectRule.objects.all().delete()
        self.assertNotIn('id="eiSubjects"', self.page())

    def test_numbers_follow_db_page_and_api(self):
        EntranceExam.objects.filter(pk=self.exam.pk).update(
            duration_minutes=80, total_questions=33, correct_points=Decimal("2"), penalty_points=Decimal("0.5"),
            skip_points=Decimal("0.1"))
        html = self.page()
        self.assertIn('id="eiMinutes">80<', html)
        self.assertIn('id="eiCount">1<', html)          # реальное число вопросов в тесте, а не поле «Всего вопросов» (33)
        self.assertIn("+2<", html)
        self.assertIn(">−0.5<", html)
        self.assertIn('id="eiSkip">+0.1<', html)
        self.assertEqual(self.api()["config"], {"total_questions": 1, "duration_minutes": 80, "points_correct": 2.0,
                                                 "points_wrong": 0.5, "points_skip": 0.1})

    def test_api_has_exam_test_and_subjects(self):
        d = self.api()
        self.assertEqual(d["test"]["title"]["uz"], "Sample")
        self.assertEqual([(s["name"]["uz"], s["count"]) for s in d["subjects"]], [("Math", 25), ("English", 15)])

    def test_empty_duration_and_total_fall_back(self):
        EntranceExam.objects.filter(pk=self.exam.pk).update(duration_minutes=None, total_questions=None)
        c = self.api()["config"]
        self.assertEqual((c["total_questions"], c["duration_minutes"]), (1, 90))    # реальные вопросы теста, запасные 90
        ExamSubjectRule.objects.all().delete()
        self.assertEqual(self.api()["config"]["total_questions"], 1)               # число вопросов теста

    def test_track_exam_without_sample_is_not_used_for_start(self):
        t2 = UniversityTrack.objects.create(university=self.d["university"], direction=self.d["direction"],
                                            track_name="T2", bachelor_years=4, bg_img="x.jpg")
        other = EntranceExam.objects.create(name="NoTest", correct_points=1, penalty_points=0, duration_minutes=5,
                                            total_questions=1)
        other.university_tracks.add(t2)
        html = self.client.get(f"/exam-instructions.html?track={t2.pk}").content.decode()
        self.assertIn('id="eiMinutes">90<', html)     # тот же экзамен, что откроет exam-format
        self.assertEqual(self.client.get(f"/exam-format.html?track={t2.pk}").status_code, 200)

    def test_pages_404_without_sample(self):
        SampleTest.objects.all().delete()
        for u in ("/exam-format.html", "/result.html"):
            self.assertEqual(self.client.get(u).status_code, 404, u)
        self.assertEqual(self.client.get(f"/api/exam/{self.exam.pk}/sample/").status_code, 404)

    def test_result_page_uses_skip_points_and_track(self):
        html = self.client.get(f"/result.html?track={self.track.pk}").content.decode()
        self.assertIn("C.points_skip", html)
        self.assertIn(f"exam-instructions.html?track={self.track.pk}", html)


class ExamAdminValidationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_superuser("a", "a@a.a", "p")
        cls.math = Subject.objects.create(name="Math")
        cls.eng = Subject.objects.create(name="English")
        cls.exam = EntranceExam.objects.create(name="E", correct_points=1, penalty_points="0.25", duration_minutes=80,
                                               total_questions=40)

    def post(self, rules, total=40):
        from django.urls import reverse
        self.client.force_login(self.user)
        data = {
            "name": "E", "name_uz": "E", "name_ru": "", "name_en": "", "desc_uz": "", "desc_ru": "", "desc_en": "",
            "desc": "", "correct_points": "1", "penalty_points": "0.25", "skip_points": "0",
            "duration_minutes": "80", "total_questions": str(total),
            "subject_rules-TOTAL_FORMS": str(len(rules)), "subject_rules-INITIAL_FORMS": "0",
            "subject_rules-MIN_NUM_FORMS": "0", "subject_rules-MAX_NUM_FORMS": "1000",
            "sample_tests-TOTAL_FORMS": "0", "sample_tests-INITIAL_FORMS": "0",
            "sample_tests-MIN_NUM_FORMS": "0", "sample_tests-MAX_NUM_FORMS": "1000",
        }
        for i, (subj, n) in enumerate(rules):
            data[f"subject_rules-{i}-subject"] = subj.pk
            data[f"subject_rules-{i}-questions_count"] = n
        return self.client.post(reverse("admin:core_entranceexam_change", args=[self.exam.pk]), data)

    def test_sum_must_match_total(self):
        r = self.post([(self.math, 10)])
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Сумма вопросов по предметам (10) не равна «Всего вопросов» (40)")
        self.assertEqual(ExamSubjectRule.objects.count(), 0)

    def test_matching_sum_saves(self):
        r = self.post([(self.math, 25), (self.eng, 15)])
        self.assertEqual(r.status_code, 302)
        self.assertEqual(ExamSubjectRule.objects.count(), 2)

    def test_duplicate_subject_rejected(self):
        r = self.post([(self.math, 20), (self.math, 20)])
        self.assertContains(r, "указан в правилах дважды")

    def test_no_rules_is_ok(self):
        self.assertEqual(self.post([]).status_code, 302)
