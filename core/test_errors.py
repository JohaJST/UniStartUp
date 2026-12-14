"""Страницы ошибок: коды ответа, языки, JSON для API, автономные 500/503, ключи переводов."""

import json
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.core.cache import cache
from django.template.loader import render_to_string
from django.test import Client, RequestFactory, SimpleTestCase, TestCase, override_settings

from core import error_views
from src.middleware import ErrorPagesMiddleware

I18N_DIR = Path(settings.BASE_DIR) / "static" / "i18n"
NAV_LINKS = ("/directions.html", "/universities.html", "/exam-instructions.html", "/prep-course.html")


def lang_client(lang):
    c = Client(raise_request_exception=False)
    c.cookies["qb_lang"] = lang
    return c


@override_settings(DEBUG=False)
class ErrorPagesTests(TestCase):
    def setUp(self):
        cache.clear()

    def assert_site_page(self, r, status, key):
        self.assertEqual(r.status_code, status)
        html = r.content.decode()
        self.assertIn(f'data-i18n="err_{key}_title"', html)
        self.assertIn("err__links", html)  # кнопки направлений
        for link in NAV_LINKS:
            self.assertIn(f'href="{link}"', html)
        self.assertIn('href="/"', html)
        self.assertIn("errors.css", html)
        return html

    def test_404_in_three_languages(self):
        titles = set()
        for lang in ("uz", "ru", "en"):
            r = lang_client(lang).get("/net-takoi-stranicy/", secure=True)
            html = self.assert_site_page(r, 404, "404")
            titles.add(json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))["err_404_title"])
            self.assertIn(f'lang="{lang}"', html)
            self.assertIn(json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))["err_404_title"], html)
        self.assertEqual(len(titles), 3)

    def test_400_bad_host(self):
        r = lang_client("ru").get("/", HTTP_HOST="evil.example.com", secure=True)
        self.assert_site_page(r, 400, "400")

    def test_403_handler(self):
        r = error_views.permission_denied(RequestFactory().get("/x/"))
        self.assertEqual(r.status_code, 403)
        self.assertIn("err_403_title", r.content.decode())

    def test_csrf_failure_page(self):
        c = Client(enforce_csrf_checks=True, raise_request_exception=False)
        r = c.post("/prep-course.html", {"a": 1}, secure=True)
        html = self.assert_site_page(r, 403, "csrf")
        self.assertIn("err_reload", html)  # кнопка «Обновить»

    def test_api_gets_json(self):
        r = Client().get("/api/net-takoi/", secure=True)
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.json(), {"ok": False, "error": "404"})
        r = Client().get("/api/lead/", secure=True)  # POST-only
        self.assertEqual(r.status_code, 405)
        self.assertEqual(r.json()["error"], "405")

    def test_405_html_page(self):
        req = RequestFactory().get("/prep-course.html")
        resp = ErrorPagesMiddleware(lambda r: __import__("django.http").http.HttpResponseNotAllowed(["POST"]))(req)
        self.assertEqual(resp.status_code, 405)
        self.assertEqual(resp["Allow"], "POST")
        self.assertIn("err_405_title", resp.content.decode())

    def test_429_page_has_retry_after(self):
        r = error_views.too_many_requests(RequestFactory().get("/x/"), retry_after=900)
        self.assertEqual(r.status_code, 429)
        self.assertEqual(r["Retry-After"], "900")
        self.assertIn("err_429_title", r.content.decode())

    def test_admin_login_throttle_uses_page(self):
        url = "/" + settings.ADMIN_URL + "login/"
        last = None
        for _ in range(12):
            last = Client().post(url, {"username": "a", "password": "b"}, secure=True)
        self.assertEqual(last.status_code, 429)
        self.assertIn("err_429_title", last.content.decode())
        self.assertIn("Retry-After", last)

    def test_render_failure_falls_back_to_standalone(self):
        with mock.patch("core.error_views.render_to_string", side_effect=[RuntimeError("boom"), render_to_string("500.html")]):
            r = error_views.page_not_found(RequestFactory().get("/x/"))
        self.assertEqual(r.status_code, 404)
        self.assertIn("500", r.content.decode())

    def test_500_is_standalone_page(self):
        with mock.patch("core.views.home", side_effect=RuntimeError("boom")):
            # urls уже связаны с исходной функцией, поэтому ломаем рендер главной
            with mock.patch("core.views.render", side_effect=RuntimeError("boom")):
                r = Client(raise_request_exception=False).get("/", secure=True)
        self.assertEqual(r.status_code, 500)
        html = r.content.decode()
        self.assertIn("500", html)
        self.assertNotIn("<script", html)
        self.assertNotIn("stylesheet", html)

    def test_maintenance_503(self):
        with override_settings(MAINTENANCE_MODE=True, MAINTENANCE_RETRY_AFTER=120):
            r = Client().get("/", secure=True)
            self.assertEqual(r.status_code, 503)
            self.assertEqual(r["Retry-After"], "120")
            self.assertIn("503", r.content.decode())
            self.assertEqual(Client().get("/api/lead/", secure=True).status_code, 503)
        self.assertEqual(Client().get("/", secure=True).status_code, 200)


class ErrorTemplatesTests(SimpleTestCase):
    def test_standalone_pages_have_no_external_dependencies(self):
        for name in ("500.html", "503.html"):
            html = render_to_string(name)
            self.assertNotIn("{%", html)
            for lang in ("uz", "ru", "en"):
                self.assertIn(f'lang="{lang}"', html, name)
            self.assertNotRegex(html, r"https?://|<script|<link|@import", name)
            self.assertIn('href=""', html)  # кнопка «обновить» без JS

    def test_translation_keys_exist(self):
        keys = [f"err_{k}_{p}" for k in ("400", "403", "csrf", "404", "405", "429") for p in ("title", "text")]
        keys += ["err_back_home", "err_go_back", "err_reload", "err_hint_title", "err_d_dirs", "err_d_unis", "err_d_exam", "err_d_course"]
        for lang in ("uz", "ru", "en"):
            data = json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))
            for k in keys:
                self.assertTrue(data.get(k), f"{lang}: нет {k}")
