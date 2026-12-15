"""Импорт/экспорт в админке: права, форматы, переводы, связи, безопасность. Запуск: python manage.py test core"""

import io
import json
import tempfile

from django.apps import apps
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from core import data_exchange as dx
from core.models import (Analiz_Steps, Direction, DirectionJob, ExamSubjectRule, Faculty, Instruction, Lead,
                         QuestionTopic, SampleQuestion, Subject, TopicMaterial, TrackSubject, University,
                         UniversityTrack)
from core.testing_data import make_site_data

CORE_MODELS = list(apps.get_app_config("core").get_models())


def url(model, name):
    return reverse(f"admin:core_{model._meta.model_name}_{name}")


class Base(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._media = tempfile.TemporaryDirectory()
        cls._override = override_settings(MEDIA_ROOT=cls._media.name)
        cls._override.enable()
        default_storage.save("tracks/backgrounds/x.jpg", ContentFile(b"x"))

    @classmethod
    def tearDownClass(cls):
        cls._override.disable()
        cls._media.cleanup()
        super().tearDownClass()

    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.root = User.objects.create_superuser("root", "r@example.com", "pw")
        cls.staff = User.objects.create_user("staff", "s@example.com", "pw", is_staff=True)
        cls.data = make_site_data()

    def login(self, user):
        self.client.force_login(user)

    def upload(self, model, name, content, fmt):
        """Шаг 1 импорта (предпросмотр). fmt — индекс формата в списке SAFE_FORMATS."""
        if isinstance(content, str):
            content = content.encode("utf-8")
        f = SimpleUploadedFile(name, content)
        return self.client.post(url(model, "import"), {"import_file": f, "format": str(fmt), "resource": "0"})

    def csv_import(self, model, text, confirm=True):
        r = self.upload(model, "data.csv", text, 0)
        self.assertEqual(r.status_code, 200, r.content[:300])
        if confirm and "confirm_form" in r.context and not r.context["result"].has_errors():
            form = r.context["confirm_form"]
            self.client.post(url(model, "process_import"), {
                "import_file_name": form.initial["import_file_name"],
                "original_file_name": form.initial["original_file_name"],
                "format": form.initial["format"], "resource": "0"})
        return r

    def export_rows(self, model, fmt=0):
        r = self.client.post(url(model, "export"), {"format": str(fmt), "resource": "0",
                                                      **{f"{dx.resource_for(model).__name__.lower()}_{n}": "on"
                                                         for n in dx.resource_for(model)().fields}})
        self.assertEqual(r.status_code, 200)
        return r


class PermissionTests(Base):
    def test_every_model_admin_has_import_export(self):
        for model in CORE_MODELS:
            self.assertIsInstance(admin.site._registry[model], dx.SuperuserImportExportMixin, model.__name__)

    def test_superuser_pages_open_for_every_model(self):
        self.login(self.root)
        for model in CORE_MODELS:
            self.assertEqual(self.client.get(url(model, "import")).status_code, 200, model.__name__)
            self.assertEqual(self.client.get(url(model, "export")).status_code, 200, model.__name__)
            self.assertContains(self.client.get(url(model, "changelist")), "import/", msg_prefix=model.__name__)

    def test_staff_even_with_model_perms_is_denied(self):
        from django.contrib.auth.models import Permission
        self.staff.user_permissions.set(Permission.objects.all())
        self.login(self.staff)
        for name in ("import", "export"):
            self.assertEqual(self.client.get(url(Direction, name)).status_code, 403, name)
        r = self.client.get(url(Direction, "changelist"))
        self.assertNotContains(r, "/import/")


class ExportTests(Base):
    def test_export_every_model_in_all_formats(self):
        self.login(self.root)
        for model in CORE_MODELS:
            for fmt in range(3):
                r = self.export_rows(model, fmt)
                self.assertTrue(len(r.content) > 0, f"{model.__name__} fmt={fmt}")

    def test_csv_has_bom_translation_columns_and_natural_keys(self):
        self.login(self.root)
        text = self.export_rows(UniversityTrack).content.decode("utf-8-sig")
        header = text.splitlines()[0].split(",")
        for col in ("track_name_uz", "track_name_ru", "track_name_en", "university", "direction", "bg_img"):
            self.assertIn(col, header)
        self.assertNotIn("track_name", header)  # колонка «текущего языка» не нужна
        self.assertIn("Uni", text)  # университет по названию
        self.assertTrue(self.export_rows(UniversityTrack).content.startswith(b"\xef\xbb\xbf"))

    def test_m2m_exported_as_natural_keys(self):
        self.login(self.root)
        text = self.export_rows(type(self.data["exam"])).content.decode("utf-8-sig")
        self.assertIn("Uni | Track", text)

    def test_formula_injection_escaped_in_csv_and_xlsx(self):
        Lead.objects.create(name="=HYPERLINK(\"http://evil\",\"x\")", phone="+998 90 111 22 33", track="@cmd")
        self.login(self.root)
        csv_text = self.export_rows(Lead, 0).content.decode("utf-8-sig")
        self.assertIn("'=HYPERLINK", csv_text)
        self.assertIn("'@cmd", csv_text)
        self.assertIn("'+998 90 111 22 33", csv_text)
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(self.export_rows(Lead, 1).content))
        cells = [c.value for row in wb.active.iter_rows() for c in row if isinstance(c.value, str)]
        self.assertFalse([c for c in cells if c.startswith(("=", "@", "+"))])
        self.assertTrue(any(c.startswith("'=HYPERLINK") for c in cells))

    def test_export_selected_rows_action(self):
        self.login(self.root)
        r = self.client.post(url(Direction, "changelist"), {"action": "export_admin_action",
                                                            "_selected_action": [self.data["direction"].pk]})
        self.assertEqual(r.status_code, 200)  # форма выбора формата


class ImportTests(Base):
    def test_create_and_update_with_translations(self):
        self.login(self.root)
        csv = "id,name_uz,name_ru,name_en,short_desc_uz,short_desc_ru,short_desc_en,desc_uz,desc_ru,desc_en,category,icon\n" \
              ",Yangi,Новое,New,,,,,,,texnik,it\n"
        r = self.csv_import(Direction, csv)
        self.assertEqual(Direction.objects.get(name_ru="Новое").name_uz, "Yangi")
        pk = Direction.objects.get(name_ru="Новое").pk
        self.csv_import(Direction, csv.replace(",Yangi,", f"{pk},Yangi,").replace("Новое", "Обновлено").replace(",texnik", ",aniq"))
        d = Direction.objects.get(pk=pk)
        self.assertEqual((d.name_ru, d.category), ("Обновлено", "aniq"))
        self.assertEqual(Direction.objects.filter(name_en="New").count(), 1)

    def test_fk_by_natural_key_and_by_id(self):
        self.login(self.root)
        csv = "id,university,name_uz,name_ru,name_en,desc_uz,desc_ru,desc_en,order\n" \
              ",Uni,F1,Ф1,F1,,,,1\n" \
              f",{self.data['university'].pk},F2,Ф2,F2,,,,2\n"
        self.csv_import(Faculty, csv)
        self.assertEqual(Faculty.objects.filter(university=self.data["university"]).count(), 2)

    def test_unknown_fk_reports_row_error_and_imports_nothing(self):
        self.login(self.root)
        csv = "id,university,name_uz,name_ru,name_en,order\n,Нет такого,F1,Ф1,F1,1\n"
        r = self.csv_import(Faculty, csv)
        self.assertTrue(r.context["result"].has_errors() or r.context["result"].has_validation_errors())
        self.assertContains(r, "не найден")
        self.assertEqual(Faculty.objects.count(), 0)

    def test_ambiguous_natural_key_is_an_error(self):
        University.objects.create(name="Uni", location="Другой город")
        self.login(self.root)
        r = self.csv_import(Faculty, "id,university,name_uz,name_ru,name_en,order\n,Uni,F1,Ф1,F1,1\n")
        self.assertContains(r, "неоднозначно")
        self.assertEqual(Faculty.objects.count(), 0)

    def test_m2m_natural_keys(self):
        exam = self.data["exam"]
        self.login(self.root)
        exam.university_tracks.clear()
        csv = f"id,name_uz,name_ru,name_en,correct_points,penalty_points,skip_points,university_tracks\n" \
              f"{exam.pk},Exam,Exam,Exam,1,0.25,0,Uni | Track\n"
        self.csv_import(type(exam), csv)
        self.assertEqual(list(exam.university_tracks.all()), [self.data["track"]])

    def test_validation_error_per_row(self):
        self.login(self.root)
        r = self.csv_import(Direction, "id,name_uz,name_ru,name_en,category,icon\n,A,A,A,wrong,it\n,B,B,B,aniq,it\n")
        self.assertTrue(r.context["result"].has_validation_errors())
        self.assertEqual(Direction.objects.filter(name_ru__in=["A", "B"]).count(), 0)  # всё или ничего

    def test_phone_roundtrip_keeps_plus(self):
        Lead.objects.create(name="Ali", phone="+998 90 111 22 33")
        self.login(self.root)
        text = self.export_rows(Lead).content.decode("utf-8-sig")
        Lead.objects.all().delete()
        self.csv_import(Lead, text)
        self.assertEqual(Lead.objects.get().phone, "+998 90 111 22 33")

    def test_file_field_accepts_only_existing_media_path(self):
        self.login(self.root)
        base = "id,university,direction,track_name_uz,track_name_ru,track_name_en,bachelor_years,bg_img\n"
        r = self.csv_import(UniversityTrack, base + ",Uni,Dir,T,T,T,4,tracks/backgrounds/x.jpg\n")
        self.assertEqual(UniversityTrack.objects.count(), 2)  # существующий файл принят
        UniversityTrack.objects.exclude(pk=self.data["track"].pk).delete()
        for bad in ("../../etc/passwd", "/etc/passwd", "tracks/nonexistent.jpg"):
            r = self.csv_import(UniversityTrack, base + f",Uni,Dir,T,T,T,4,{bad}\n")
            self.assertTrue(r.context["result"].has_errors() or r.context["result"].has_validation_errors(), bad)
        self.assertEqual(UniversityTrack.objects.count(), 1)

    def test_roundtrip_every_model_export_then_import_changes_nothing(self):
        make = self.data
        DirectionJob.objects.create(direction=make["direction"], name="Инженер")
        Lead.objects.create(name="Ali", phone="+998 90 111 22 33")
        Faculty.objects.create(university=make["university"], name="Fac")
        TrackSubject.objects.create(university_track=make["track"], subject=make["subject"], goal_chip="=1+1")
        ExamSubjectRule.objects.create(entrance_exam=make["exam"], subject=make["subject"], questions_count=10)
        tm = TopicMaterial.objects.create(subject=make["subject"], language="ru", youtube_url="https://youtu.be/x")
        Instruction.objects.create(topic_material=tm, title="Шаг 1", num=1)
        QuestionTopic.objects.create(name="Алгебра")
        q = SampleQuestion.objects.first()
        Analiz_Steps.objects.create(question=q, step_num=1, text="шаг", math="x^2")
        self.login(self.root)
        for model in CORE_MODELS:
            before = model.objects.count()
            self.assertTrue(before, f"{model.__name__}: нет тестовых данных")
            text = self.export_rows(model).content.decode("utf-8-sig")
            r = self.csv_import(model, text)
            self.assertIn("result", r.context, f"{model.__name__}: {r.context['form'].errors if 'form' in r.context else ''}")
            res = r.context["result"]
            self.assertFalse(res.has_errors() or res.has_validation_errors(), f"{model.__name__}: {res.row_errors()} {[v.error_dict for v in res.invalid_rows]}")
            self.assertEqual(model.objects.count(), before, model.__name__)

    def test_json_import(self):
        self.login(self.root)
        payload = json.dumps([{"id": "", "name_uz": "J", "name_ru": "J", "name_en": "J", "icon": "calc"}])
        r = self.upload(Subject, "s.json", payload, 2)
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.context["result"].has_errors())


class UploadGuardTests(Base):
    def setUp(self):
        self.login(self.root)

    def post_invalid(self, name, content, fmt=0):
        r = self.upload(Direction, name, content, fmt)
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.context["form"].errors.get("import_file"), name)
        self.assertEqual(Direction.objects.count(), 1)

    def test_wrong_extension(self):
        self.post_invalid("evil.exe", b"MZ")
        self.post_invalid("data.html", b"<script>alert(1)</script>")

    def test_too_big(self):
        self.post_invalid("big.csv", b"a," * (dx.MAX_IMPORT_FILE_BYTES // 2 + 10))

    def test_fake_xlsx_and_json_and_binary_csv(self):
        self.post_invalid("x.xlsx", b"not a zip", 1)
        self.post_invalid("x.json", b"<html>", 2)
        self.post_invalid("x.csv", b"id\x00name")

    def test_zip_bomb_xlsx(self):
        import zipfile
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("xl/workbook.xml", "0" * (dx.MAX_XLSX_UNPACKED_BYTES + 1))
        self.post_invalid("bomb.xlsx", buf.getvalue(), 1)

    def test_row_limit(self):
        old = dx.MAX_IMPORT_ROWS
        dx.MAX_IMPORT_ROWS = 2
        try:
            rows = "".join(f",N{i},N{i},N{i}\n" for i in range(3))
            r = self.upload(Direction, "d.csv", "id,name_uz,name_ru,name_en\n" + rows, 0)
            self.assertNotEqual(r.status_code, 500)
            self.assertEqual(Direction.objects.count(), 1)
        finally:
            dx.MAX_IMPORT_ROWS = old


class CspTests(Base):
    def test_admin_pages_have_no_inline_handlers_or_unnonced_scripts(self):
        import re
        self.login(self.root)
        for model in CORE_MODELS[:3]:
            for name in ("import", "export", "changelist"):
                html = self.client.get(url(model, name)).content.decode()
                self.assertFalse(re.findall(r"<[a-zA-Z][^>]*\son[a-z]+\s*=", html), f"{model.__name__}/{name}")
                for tag in re.findall(r"<script\b[^>]*>", html):
                    if "src=" not in tag:
                        self.assertIn("nonce=", tag, f"{model.__name__}/{name}: {tag}")
        html = self.client.get(url(Direction, "export")).content.decode()
        self.assertIn("admin-export-toggle.js", html)
        self.assertIn("Выбрать все", html)


class HelpersTests(TestCase):
    def test_escape_roundtrip(self):
        for v in ("=1+1", "+998 90", "-5", "@x", "\tx"):
            self.assertEqual(dx.unescape_formula(dx.escape_formula(v)), v)
        self.assertEqual(dx.escape_formula("обычный"), "обычный")
        self.assertEqual(dx.escape_formula(5), 5)
        self.assertEqual(dx.unescape_formula("'quoted"), "'quoted")  # не формула — не трогаем

    def test_search_still_works(self):
        make_site_data()
        r = self.client.get("/uz/")  # публичная часть не затронута
        self.assertEqual(r.status_code, 200)
