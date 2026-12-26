"""Страницы ошибок: 404 в стиле сайта на трёх языках, 500 не зависит от БД и контекста."""

from django.template.loader import render_to_string
from django.test import Client, TestCase, override_settings


class ErrorPagesTests(TestCase):
    @override_settings(DEBUG=False)
    def test_404_is_site_page(self):
        for lang in ("uz", "ru", "en"):
            c = Client()
            c.cookies["qb_lang"] = lang
            r = c.get("/net-takoi-stranicy/", secure=True)
            self.assertEqual(r.status_code, 404)
            self.assertIn('data-i18n="err_404_title"', r.content.decode())

    def test_500_template_is_standalone(self):
        html = render_to_string("500.html")
        self.assertIn("500", html)
        self.assertNotIn("{%", html)
