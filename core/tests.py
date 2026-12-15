"""
Проверки системы переводов.  Запуск:  python manage.py test core
"""

import json
import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

LANGS = [code for code, _ in settings.LANGUAGES]
I18N_DIR = Path(settings.BASE_DIR) / "static" / "i18n"
PLURAL_FORMS = {"zero", "one", "two", "few", "many", "other"}

SCAN_FILES = [
    Path(settings.BASE_DIR) / "templates" / "base.html",
    *sorted((Path(settings.BASE_DIR) / "templates" / "qabul_uz_full_multipage_site").glob("*.html")),
    *sorted(p for p in (Path(settings.BASE_DIR) / "static" / "js").glob("*.js") if p.name != "i18n.js"),
]
KEY_PATTERNS = [
    r'data-i18n="([a-z0-9_]+)"',
    r'data-i18n-placeholder="([a-z0-9_]+)"',
    r"\bt\('([a-z0-9_]+)'",
    r"{% block title_key %}([a-z0-9_]+){% endblock %}",
    r"setAttribute\('data-i18n', '([a-z0-9_]+)'",
]


def load(lang):
    data = json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))
    data.pop("_meta", None)
    return data


def placeholders(value):
    texts = value.values() if isinstance(value, dict) else [value]
    return {name for text in texts for name in re.findall(r"\{(\w+)\}", text)}


class StaticTranslationsTests(SimpleTestCase):
    def test_all_languages_have_same_keys(self):
        base = set(load(settings.LANGUAGE_CODE))
        for lang in LANGS:
            keys = set(load(lang))
            self.assertEqual(keys - base, set(), f"{lang}.json: лишние ключи")
            self.assertEqual(base - keys, set(), f"{lang}.json: не хватает ключей")

    def test_values_and_placeholders(self):
        base = load(settings.LANGUAGE_CODE)
        for lang in LANGS:
            for key, value in load(lang).items():
                if isinstance(value, dict):
                    self.assertIn("other", value, f"{lang}:{key} — нет формы other")
                    self.assertLessEqual(set(value), PLURAL_FORMS, f"{lang}:{key}")
                    if lang == "ru":
                        self.assertLessEqual({"one", "few", "many"}, set(value), f"ru:{key}")
                else:
                    self.assertIsInstance(value, str, f"{lang}:{key}")
                self.assertEqual(
                    placeholders(value) - {"brand"},
                    placeholders(base[key]) - {"brand"},
                    f"{lang}:{key} — параметры {{…}} отличаются от {settings.LANGUAGE_CODE}",
                )

    def test_every_used_key_exists(self):
        keys = set(load(settings.LANGUAGE_CODE)) | {"theme_to_dark", "theme_to_light"}
        missing = {}
        for path in SCAN_FILES:
            text = path.read_text(encoding="utf-8")
            found = {m for pattern in KEY_PATTERNS for m in re.findall(pattern, text)}
            for attr in re.findall(r'data-i18n-attr="([^"]+)"', text):
                found |= {pair.split(":", 1)[1].strip() for pair in attr.split(";") if ":" in pair}
            if found - keys:
                missing[path.name] = sorted(found - keys)
        self.assertEqual(missing, {}, "ключи есть в разметке/JS, но нет в static/i18n/*.json")


class LanguageSelectionTests(SimpleTestCase):
    """Язык страницы задаёт префикс адреса (/uz/, /ru/, /en/); cookie и Accept-Language нужны только для «/»."""

    databases = {"default"}  # страницы читают БД

    def test_prefix_sets_page_language(self):
        for lang in LANGS:
            html = self.client.get(f"/{lang}/").content.decode()
            self.assertIn(f'<html lang="{lang}">', html)
            self.assertIn('id="qb-i18n"', html)
            self.assertTrue(f'"nav_home":"{load(lang)["nav_home"]}"' in html, f"{lang}: словарь не встроен")

    def test_prefix_wins_over_cookie_and_browser_language(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        html = self.client.get("/ru/", HTTP_ACCEPT_LANGUAGE="uz").content.decode()
        self.assertIn('<html lang="ru">', html)

    def test_unknown_cookie_falls_back_to_default(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "de"
        r = self.client.get("/", HTTP_ACCEPT_LANGUAGE="")
        self.assertRedirects(r, f"/{settings.LANGUAGE_CODE}/", status_code=302, fetch_redirect_response=False)

    def test_browser_language_used_without_cookie(self):
        r = self.client.get("/", HTTP_ACCEPT_LANGUAGE="ru-RU,ru;q=0.9")
        self.assertRedirects(r, "/ru/", status_code=302, fetch_redirect_response=False)

    def test_admin_is_always_russian(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        response = self.client.get("/admin/login/")
        self.assertEqual(response.headers.get("Content-Language"), "ru")

    def test_all_pages_render(self):
        from core.testing_data import make_site_data, page_urls
        urls = page_urls(make_site_data())
        pages = [
            "/uz/", "/uz/directions.html", "/uz/direction-detail.html", "/uz/universities.html",
            "/uz/university-detail.html", "/uz/track-detail.html", "/uz/subject-materials.html",
            "/uz/subject-language.html", "/uz/exam-instructions.html", "/uz/exam-format.html", "/uz/result.html",
            "/uz/prep-course.html",
        ]
        for url in pages:
            url = urls.get(url, url)
            for lang in LANGS:
                response = self.client.get(url.replace("/uz/", f"/{lang}/", 1))
                self.assertEqual(response.status_code, 200, f"{url} [{lang}]")
                self.assertContains(response, f'<html lang="{lang}">')


class ModelTranslationTests(SimpleTestCase):
    # makemigrations --check читает таблицу применённых миграций.
    databases = {"default"}

    def test_translated_fields_registered(self):
        from modeltranslation.translator import translator

        from core.models import Direction, University

        for model, field in [(Direction, "name"), (University, "desc")]:
            options = translator.get_options_for_model(model)
            self.assertIn(field, options.fields)
            for lang in LANGS:
                model._meta.get_field(f"{field}_{lang}")

    def test_all_translated_fields_have_columns(self):
        """Каждое поле из core/translation.py существует в модели и имеет _uz/_ru/_en."""
        from modeltranslation.translator import translator

        for model in translator.get_registered_models():
            if model._meta.app_label != "core":
                continue
            for field in translator.get_options_for_model(model).fields:
                model._meta.get_field(field)
                for lang in LANGS:
                    model._meta.get_field(f"{field}_{lang}")


class UniversityLogoTests(SimpleTestCase):
    databases = {"default"}  # страницы читают БД

    def test_logo_file_is_picked_up_by_name(self):
        """Файл <slug>.png в static/images/universities/logos/ находится без правки кода."""
        import tempfile
        from unittest import mock

        from src import context_processors as cp

        with tempfile.TemporaryDirectory() as tmp:
            logos = Path(tmp)
            (logos / "inha.png").write_bytes(b"x")
            (logos / "TTPU.svg").write_bytes(b"x")
            (logos / "README.md").write_text("не логотип")
            with mock.patch.object(cp, "_LOGOS_DIR", logos):
                self.assertEqual(cp.uni_logos(), {"inha": "inha.png", "ttpu": "TTPU.svg"})

    def test_logos_are_embedded_in_page(self):
        self.assertContains(self.client.get("/uz/universities.html"), 'id="ug-logos"')


class LeadTests(SimpleTestCase):
    databases = {"default"}

    def test_landing_has_lead_form_in_modal(self):
        response = self.client.get("/uz/prep-course.html")
        self.assertContains(response, 'id="lpLeadForm"')
        self.assertContains(response, 'data-url="/api/lead/"')
        self.assertContains(response, "csrfmiddlewaretoken")

    def test_old_prep_template_removed(self):
        from django.template.loader import get_template
        from django.template import TemplateDoesNotExist
        with self.assertRaises(TemplateDoesNotExist):
            get_template("qabul_uz_full_multipage_site/prep-course.html")


# --- load_unigo_seed -------------------------------------------------------
import tempfile
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from core import models as core_models


class LoadUnigoSeedTests(TestCase):
    EXPECTED = {
        core_models.Direction: 31,
        core_models.DirectionJob: 65,
        core_models.University: 10,
        core_models.Faculty: 31,
        core_models.UniversityTrack: 137,
        core_models.Subject: 4,
        core_models.TopicMaterial: 12,
        core_models.TrackSubject: 137 * 4,
        core_models.Instruction: 12 * 4,
        core_models.QuestionTopic: 6,
        core_models.EntranceExam: 1,
        core_models.SampleTest: 1,
        core_models.SampleQuestion: 6,
        core_models.SampleAnswer: 26,
        core_models.Analiz_Steps: 23,
    }

    def run_cmd(self, *args):
        with tempfile.TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            call_command("load_unigo_seed", *args, stdout=StringIO(), stderr=StringIO())
            return media

    def test_counts(self):
        self.run_cmd()
        for model, n in self.EXPECTED.items():
            self.assertEqual(model.objects.count(), n, model.__name__)

    def test_idempotent(self):
        self.run_cmd()
        ids = set(core_models.UniversityTrack.objects.values_list("pk", flat=True))
        self.run_cmd()
        for model, n in self.EXPECTED.items():
            self.assertEqual(model.objects.count(), n, model.__name__)
        self.assertEqual(set(core_models.UniversityTrack.objects.values_list("pk", flat=True)), ids)

    def test_subjects_and_shared_materials(self):
        self.run_cmd()
        self.assertEqual(
            set(core_models.Subject.objects.values_list("name_en", flat=True)),
            {"Mathematics", "Physics", "Logic", "English"},
        )
        for subject in core_models.Subject.objects.all():
            langs = set(subject.materials.values_list("language", flat=True))
            self.assertEqual(langs, {"uz", "ru", "en"}, subject.name)
        urls = set(core_models.TopicMaterial.objects.values_list("youtube_url", "book_url"))
        self.assertEqual(urls, {("https://youtu.be/J849DNTKecA?si=ixWS5W-90xiAdwMo", "https://www.py4e.com/code3/words.txt")})

    def test_til_linked_to_ttpu(self):
        self.run_cmd()
        til = core_models.EntranceExam.objects.get()
        self.assertEqual(til.university_tracks.count(), 12)

    def test_second_run_restores_edited_fields(self):
        self.run_cmd()
        core_models.University.objects.filter(short_name="WIUT").update(phone="0")
        self.run_cmd()
        self.assertEqual(core_models.University.objects.get(short_name="WIUT").phone, "+998 71 238 74 00")

    def test_media_copied(self):
        from pathlib import Path
        with tempfile.TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media):
            call_command("load_unigo_seed", stdout=StringIO(), stderr=StringIO())
            self.assertTrue((Path(media) / "tracks/backgrounds/default-track-bg.jpg").exists())
            self.assertTrue((Path(media) / "universities/logos/wiut.png").exists())

    def test_every_track_has_same_four_subjects_and_steps(self):
        self.run_cmd()
        for track in core_models.UniversityTrack.objects.all():
            self.assertEqual(
                set(track.track_subjects.values_list("subject__name_en", flat=True)),
                {"Mathematics", "Physics", "Logic", "English"}, str(track))
        ts = core_models.TrackSubject.objects.first()
        for lang in ("uz", "ru", "en"):
            self.assertTrue(getattr(ts, "goal_chip_" + lang) and getattr(ts, "target_level_" + lang)
                            and getattr(ts, "avg_completion_time_" + lang))
        for material in core_models.TopicMaterial.objects.all():
            nums = list(material.instructions.values_list("num", flat=True))
            self.assertEqual(nums, [1, 2, 3, 4], str(material))
            self.assertTrue(all(i.title and i.desc for i in material.instructions.all()))

    def test_missing_file(self):
        with self.assertRaises(CommandError):
            call_command("load_unigo_seed", "--file", "/nonexistent.json", stdout=StringIO())


class HiddenAttributeCssTests(SimpleTestCase):
    """lists.js прячет строки через row.hidden: CSS обязан это уважать, иначе фильтры/поиск «не работают»."""

    def test_hidden_attribute_always_hides(self):
        css = (Path(settings.BASE_DIR) / "static/css/styles.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"\[hidden\]\s*\{\s*display:\s*none\s*!important")
