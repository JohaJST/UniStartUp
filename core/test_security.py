"""
Проверки безопасности: заголовки, CSP, админка, ограничение частоты,
загрузки и обязательные переменные окружения.  Запуск: python manage.py test core
"""

import os
import re
import subprocess
import sys
from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, SimpleTestCase, TestCase, override_settings

from core.validators import validate_pdf_signature
from src.throttle import client_ip

BASE = Path(settings.BASE_DIR)
HTML_FILES = [BASE / "templates" / "base.html", *sorted((BASE / "templates" / "qabul_uz_full_multipage_site").glob("*.html"))]


class TemplateHygieneTests(SimpleTestCase):
    """Шаблоны совместимы с CSP и не содержат опасных конструкций."""

    def test_inline_scripts_have_nonce(self):
        for f in HTML_FILES:
            for tag in re.findall(r"<script\b[^>]*>", f.read_text(encoding="utf-8")):
                if "src=" in tag or "application/json" in tag:  # данные, не код
                    continue
                self.assertIn('nonce="{{ csp_nonce }}"', tag, f"{f.name}: inline <script> без nonce")

    def test_no_inline_event_handlers(self):
        pattern = re.compile(r"<[a-zA-Z][^>]*\son[a-z]+\s*=", re.S)
        for f in [*HTML_FILES, *(BASE / "static" / "js").glob("*.js")]:
            text = f.read_text(encoding="utf-8")
            text = re.sub(r"<!--.*?-->", "", text, flags=re.S)  # комментарии не считаются
            self.assertFalse(pattern.search(text), f"{f.name}: inline-обработчик события (запрещён CSP)")

    def test_no_safe_filter_or_autoescape_off(self):
        for f in HTML_FILES:
            text = f.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"\|\s*safe\b", f"{f.name}: |safe")
            self.assertNotIn("autoescape off", text, f.name)

    def test_target_blank_links_have_noopener(self):
        for f in HTML_FILES:
            for tag in re.findall(r"<a\b[^>]*target=\"_blank\"[^>]*>", f.read_text(encoding="utf-8")):
                self.assertIn("noopener", tag, f"{f.name}: {tag[:80]}")


class HeadersTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_security_headers_and_csp(self):
        r = Client().get("/uz/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["X-Frame-Options"], "DENY")
        self.assertEqual(r["X-Content-Type-Options"], "nosniff")
        self.assertEqual(r["Referrer-Policy"], "strict-origin-when-cross-origin")
        self.assertEqual(r["Cross-Origin-Opener-Policy"], "same-origin")
        self.assertIn("camera=()", r["Permissions-Policy"])
        csp = r["Content-Security-Policy"]
        for part in ("default-src 'self'", "object-src 'none'", "frame-ancestors 'none'", "base-uri 'self'", "form-action 'self'"):
            self.assertIn(part, csp)
        self.assertNotIn("script-src 'self' 'unsafe-inline'", csp)
        self.assertNotIn("unsafe-eval", csp)

    def test_nonce_matches_inline_scripts(self):
        r = Client().get("/uz/")
        nonce = re.search(r"'nonce-([^']+)'", r["Content-Security-Policy"]).group(1)
        body = r.content.decode()
        tags = [t for t in re.findall(r"<script\b[^>]*>", body) if "src=" not in t and "application/json" not in t]
        self.assertTrue(tags)
        for t in tags:
            self.assertIn(f'nonce="{nonce}"', t)
        # nonce новый на каждый запрос
        nonce2 = re.search(r"'nonce-([^']+)'", Client().get("/uz/")["Content-Security-Policy"]).group(1)
        self.assertNotEqual(nonce, nonce2)

    def test_all_pages_render_with_nonce(self):
        from core.testing_data import make_site_data, page_urls
        urls = page_urls(make_site_data())
        for url in ["/uz/", "/uz/directions.html", "/uz/universities.html", "/uz/direction-detail.html", "/uz/university-detail.html",
                    "/uz/track-detail.html", "/uz/subject-language.html", "/uz/subject-materials.html",
                    "/uz/exam-instructions.html", "/uz/exam-format.html", "/uz/result.html", "/uz/prep-course.html"]:
            r = Client().get(urls.get(url, url))
            self.assertEqual(r.status_code, 200, url)
            nonce = re.search(r"'nonce-([^']+)'", r["Content-Security-Policy"]).group(1)
            for t in re.findall(r"<script\b[^>]*>", r.content.decode()):
                if "src=" not in t and "application/json" not in t:
                    self.assertIn(nonce, t, url)

    @override_settings(DEBUG=False, ALLOWED_HOSTS=["unigo.test"], SECURE_SSL_REDIRECT=True,
                       SECURE_HSTS_SECONDS=3600, SESSION_COOKIE_SECURE=True, CSRF_COOKIE_SECURE=True)
    def test_https_redirect_and_hsts(self):
        c = Client()
        r = c.get("/uz/", HTTP_HOST="unigo.test")
        self.assertEqual(r.status_code, 301)
        self.assertTrue(r["Location"].startswith("https://unigo.test"))
        r = c.get("/uz/", HTTP_HOST="unigo.test", secure=True)
        self.assertEqual(r.status_code, 200)
        self.assertIn("max-age=3600", r["Strict-Transport-Security"])

    def test_unknown_host_rejected(self):
        with override_settings(ALLOWED_HOSTS=["unigo.test"]):
            self.assertEqual(Client().get("/uz/", HTTP_HOST="evil.example").status_code, 400)

    def test_csrf_enforced_on_lead(self):
        r = Client(enforce_csrf_checks=True).post("/api/lead/", data='{"name":"a","phone":"1"}', content_type="application/json")
        self.assertEqual(r.status_code, 403)


class AdminTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_admin_lives_on_configured_url(self):
        self.assertEqual(Client().get("/" + settings.ADMIN_URL + "login/").status_code, 200)

    def test_default_admin_url_is_gone(self):
        from importlib import reload
        from django.urls import clear_url_caches
        import src.urls

        def reload_urls():
            reload(src.urls)
            clear_url_caches()

        try:
            with override_settings(ADMIN_URL="panel-x9/"):
                reload_urls()
                c = Client()
                self.assertEqual(c.get("/admin/login/").status_code, 404)
                self.assertEqual(c.get("/panel-x9/login/").status_code, 200)
        finally:
            reload_urls()  # уже вне override_settings

    def test_login_throttled_by_ip(self):
        c = Client()
        url = "/" + settings.ADMIN_URL + "login/"
        codes = [c.post(url, {"username": f"u{i}", "password": "x"}).status_code for i in range(12)]
        self.assertEqual(codes[:10], [200] * 10)
        self.assertEqual(codes[10:], [429, 429])
        self.assertIn("Retry-After", c.post(url, {"username": "z", "password": "x"}))

    def test_login_throttled_by_username_across_ips(self):
        url = "/" + settings.ADMIN_URL + "login/"
        codes = [Client().post(url, {"username": "Boss", "password": "x"}, REMOTE_ADDR=f"10.0.0.{i}").status_code for i in range(22)]
        self.assertEqual(codes[:20], [200] * 20)
        self.assertEqual(codes[20], 429)

    def test_admin_requires_login(self):
        r = Client().get("/" + settings.ADMIN_URL)
        self.assertEqual(r.status_code, 302)
        self.assertIn("login", r["Location"])

    def test_admin_login_page_has_no_csp_blockers(self):
        r = Client().get("/" + settings.ADMIN_URL + "login/")
        self.assertNotRegex(r.content.decode(), r"<script(?![^>]*(src=|nonce=))[^>]*>")


class ClientIpTests(SimpleTestCase):
    class Req:
        def __init__(self, **meta):
            self.META = meta

    def test_forwarded_header_ignored_without_proxy(self):
        with override_settings(BEHIND_PROXY=False):
            r = self.Req(REMOTE_ADDR="1.1.1.1", HTTP_X_FORWARDED_FOR="9.9.9.9")
            self.assertEqual(client_ip(r), "1.1.1.1")

    def test_forwarded_header_trusted_behind_proxy_takes_last(self):
        with override_settings(BEHIND_PROXY=True, NUM_PROXIES=1):
            r = self.Req(REMOTE_ADDR="127.0.0.1", HTTP_X_FORWARDED_FOR="6.6.6.6, 2.2.2.2")
            self.assertEqual(client_ip(r), "2.2.2.2")  # подделанное слева игнорируется


class UploadValidatorTests(SimpleTestCase):
    def test_pdf_signature(self):
        validate_pdf_signature(SimpleUploadedFile("a.pdf", b"%PDF-1.7 ..."))
        with self.assertRaises(ValidationError):
            validate_pdf_signature(SimpleUploadedFile("a.pdf", b"<script>alert(1)</script>"))

    def test_svg_allowed_but_not_html(self):
        from core.models import University
        field = University._meta.get_field("logo")
        for v in field.validators:
            v(SimpleUploadedFile("logo.svg", b"<svg/>"))
        with self.assertRaises(ValidationError):
            for v in field.validators:
                v(SimpleUploadedFile("page.html", b"<script>1</script>"))

    def test_admin_form_accepts_svg(self):
        from core.models import University
        form_field = University._meta.get_field("logo").formfield()
        svg = SimpleUploadedFile("logo.svg", b'<svg xmlns="http://www.w3.org/2000/svg"/>', content_type="image/svg+xml")
        self.assertEqual(form_field.clean(svg).name, "logo.svg")


class EnvConfigTests(SimpleTestCase):
    """Сервер не стартует с небезопасной конфигурацией."""

    def run_settings(self, **env):
        base = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
        base.update(env, DJANGO_ENV_FILE=os.devnull)
        code = "import django, os; os.environ['DJANGO_SETTINGS_MODULE']='src.settings'; from django.conf import settings; settings.SECRET_KEY"
        return subprocess.run([sys.executable, "-c", code], cwd=BASE, env=base, capture_output=True, text=True)

    GOOD = dict(
        DJANGO_SECRET_KEY="k" * 60, DJANGO_ALLOWED_HOSTS="unigo.uz", DJANGO_ADMIN_URL="panel-q7w8e9r1t2/",
        DJANGO_DB_NAME="unigo", DJANGO_DB_USER="u", DJANGO_DB_PASSWORD="p",
    )

    def test_good_prod_config_loads(self):
        self.assertEqual(self.run_settings(**self.GOOD).returncode, 0)

    def test_missing_secret_key(self):
        self.assertIn("DJANGO_SECRET_KEY", self.run_settings(**{**self.GOOD, "DJANGO_SECRET_KEY": ""}).stderr)

    def test_insecure_secret_key(self):
        self.assertIn("небезопасный", self.run_settings(**{**self.GOOD, "DJANGO_SECRET_KEY": "django-insecure-" + "a" * 60}).stderr)

    def test_missing_allowed_hosts(self):
        self.assertIn("DJANGO_ALLOWED_HOSTS", self.run_settings(**{**self.GOOD, "DJANGO_ALLOWED_HOSTS": ""}).stderr)

    def test_default_admin_url_rejected(self):
        self.assertIn("DJANGO_ADMIN_URL", self.run_settings(**{**self.GOOD, "DJANGO_ADMIN_URL": "admin/"}).stderr)

    def test_postgres_required(self):
        self.assertIn("PostgreSQL", self.run_settings(**{**self.GOOD, "DJANGO_DB_NAME": ""}).stderr)

    def _db_engine(self, **env):
        code = ("import os; os.environ['DJANGO_SETTINGS_MODULE']='src.settings'; from django.conf import settings; "
                "print(settings.DEBUG, settings.DATABASES['default']['ENGINE'])")
        base = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
        base.update(env, DJANGO_ENV_FILE=os.devnull)
        return subprocess.run([sys.executable, "-c", code], cwd=BASE, env=base, capture_output=True, text=True)

    def test_sqlite_in_prod_only_with_explicit_opt_in(self):
        no_db = {**self.GOOD, "DJANGO_DB_NAME": ""}
        # без явного флага SQLite в проде по-прежнему запрещён
        self.assertEqual(self.run_settings(**no_db).returncode, 1)
        # флаг включает SQLite, но DEBUG остаётся выключенным
        out = self._db_engine(**{**no_db, "DJANGO_ALLOW_SQLITE": "1"})
        self.assertEqual(out.stdout.strip(), "False django.db.backends.sqlite3", out.stderr)
        # остальные защиты на месте: без ключа сервер всё равно не стартует
        self.assertIn("DJANGO_SECRET_KEY", self.run_settings(**{**no_db, "DJANGO_ALLOW_SQLITE": "1", "DJANGO_SECRET_KEY": ""}).stderr)

    def test_postgres_wins_over_sqlite_flag(self):
        out = self._db_engine(**{**self.GOOD, "DJANGO_ALLOW_SQLITE": "1"})
        self.assertEqual(out.stdout.strip(), "False django.db.backends.postgresql", out.stderr)

    def test_debug_defaults_off(self):
        code = "import os; os.environ['DJANGO_SETTINGS_MODULE']='src.settings'; from django.conf import settings; print(settings.DEBUG)"
        env = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
        env.update(self.GOOD, DJANGO_ENV_FILE=os.devnull)
        out = subprocess.run([sys.executable, "-c", code], cwd=BASE, env=env, capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), "False")
