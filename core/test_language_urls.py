"""Адреса языков: /uz/, /ru/, /en/, редиректы с «/» и со старых адресов, hreflang, canonical, sitemap, robots."""

import re
import xml.etree.ElementTree as ET

from django.conf import settings
from django.test import TestCase, override_settings

from core.models import Direction

NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
LANGS = ("uz", "ru", "en")
OLD_PAGES = ("directions.html", "universities.html", "prep-course.html", "exam-instructions.html")


def links(html, rel):
    return re.findall(rf'<link rel="{rel}"[^>]*>', html)


class RootRedirectTests(TestCase):
    def test_root_uses_default_language_without_hints(self):
        r = self.client.get("/")
        self.assertEqual((r.status_code, r["Location"]), (302, "/uz/"))

    def test_root_uses_cookie_then_accept_language(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        r = self.client.get("/", HTTP_ACCEPT_LANGUAGE="ru")
        self.assertEqual((r.status_code, r["Location"]), (302, "/en/"))
        self.client.cookies.clear()
        r = self.client.get("/", HTTP_ACCEPT_LANGUAGE="ru-RU,ru;q=0.9,en;q=0.5")
        self.assertEqual(r["Location"], "/ru/")

    def test_root_keeps_query_and_is_not_cached(self):
        r = self.client.get("/?utm_source=tg")
        self.assertEqual(r["Location"], "/uz/?utm_source=tg")
        self.assertIn("no-cache", r["Cache-Control"])
        self.assertIn("Cookie", r["Vary"])
        self.assertIn("Accept-Language", r["Vary"])

    def test_no_redirect_to_other_host(self):
        for evil in ("//evil.example/", "//evil.example", "/%2F%2Fevil.example/", "/\\evil.example"):
            r = self.client.get(evil)
            location = r.get("Location", "")
            self.assertTrue(not location or (location.startswith("/") and not location.startswith("//")), (evil, location))


class LegacyRedirectTests(TestCase):
    def test_old_addresses_redirect_301_to_language(self):
        for page in OLD_PAGES:
            r = self.client.get(f"/{page}?track=3&x=1")
            self.assertEqual((r.status_code, r["Location"]), (301, f"/uz/{page}?track=3&x=1"), page)
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "ru"
        r = self.client.get("/directions.html")
        self.assertEqual((r.status_code, r["Location"]), (301, "/ru/directions.html"))
        self.assertIn("no-cache", r["Cache-Control"])

    def test_old_index(self):
        r = self.client.get("/index")
        self.assertEqual((r.status_code, r["Location"]), (301, "/uz/index"))
        r = self.client.get("/uz/index")
        self.assertEqual((r.status_code, r["Location"]), (301, "/uz/"))

    def test_language_without_trailing_slash(self):
        r = self.client.get("/ru")
        self.assertEqual((r.status_code, r["Location"]), (301, "/ru/"))

    def test_unknown_prefix_and_pages_are_404(self):
        for url in ("/de/", "/ru/net-takoi.html", "/net-takoi.html", "/ru/directions.html/"):
            self.assertEqual(self.client.get(url).status_code, 404, url)

    def test_404_page_is_in_language_of_url(self):
        html = self.client.get("/en/nope.html").content.decode()
        self.assertIn('<html lang="en">', html)
        self.assertIn('href="/en/"', html)


class UnprefixedAddressesTests(TestCase):
    def test_api_sitemap_robots_have_no_prefix(self):
        for url in ("/robots.txt", "/sitemap.xml"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertEqual(self.client.get("/api/exam/999/sample/").status_code, 404)  # свой 404, не редирект
        self.assertNotIn(self.client.post("/api/lead/", {}).status_code, (301, 302))  # POST не редиректим

    def test_admin_stays_unprefixed_and_russian(self):
        r = self.client.get("/" + settings.ADMIN_URL + "login/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Language"], "ru")
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        self.assertEqual(self.client.get("/" + settings.ADMIN_URL + "login/")["Content-Language"], "ru")

    def test_prefixed_pages_do_not_vary_or_set_cookie(self):
        r = self.client.get("/ru/directions.html")
        self.assertNotIn("Vary", r)
        self.assertNotIn(settings.LANGUAGE_COOKIE_NAME, r.cookies)
        self.assertEqual(r["Content-Language"], "ru")

    def test_reverse_follows_active_language(self):
        html = self.client.get("/en/directions.html").content.decode()
        self.assertIn('href="/en/universities.html"', html)
        self.assertIn('href="/en/"', html)
        self.assertNotIn('href="/uz/universities.html"', html)


class HreflangTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.d = Direction.objects.create(name="Kiber", name_ru="Кибер", name_en="Cyber", icon="it")

    def test_every_language_page(self):
        paths = ["/{l}/", "/{l}/directions.html", "/{l}/prep-course.html", "/{l}/direction-detail.html?id=%d" % self.d.pk]
        for tpl in paths:
            for lang in LANGS:
                url = tpl.format(l=lang)
                r = self.client.get(url)
                self.assertEqual(r.status_code, 200, url)
                html = r.content.decode()
                self.assertIn(f'<html lang="{lang}">', html)
                self.assertIn(f'<link rel="canonical" href="http://testserver{url}">', html)
                alts = links(html, "alternate")
                self.assertEqual(len(alts), 4, url)  # uz, ru, en, x-default: без дублей
                for code in LANGS:
                    self.assertIn(f'<link rel="alternate" hreflang="{code}" href="http://testserver{tpl.format(l=code)}">', alts)
                self.assertIn(f'<link rel="alternate" hreflang="x-default" href="http://testserver{tpl.format(l="uz")}">', alts)
                self.assertEqual(len(links(html, "canonical")), 1)

    def test_og_locale(self):
        html = self.client.get("/ru/directions.html").content.decode()
        self.assertIn('<meta property="og:locale" content="ru_RU">', html)
        self.assertIn('<meta property="og:locale:alternate" content="uz_UZ">', html)
        self.assertIn('<meta property="og:locale:alternate" content="en_US">', html)
        self.assertNotIn('og:locale:alternate" content="ru_RU"', html)

    def test_noindex_page_has_no_alternates(self):
        html = self.client.get("/ru/exam-instructions.html").content.decode()
        self.assertFalse(links(html, "alternate"))
        self.assertIn("noindex", html)

    @override_settings(SITE_URL="https://unigo.example")
    def test_site_url(self):
        html = self.client.get("/en/directions.html").content.decode()
        self.assertIn('hreflang="ru" href="https://unigo.example/ru/directions.html"', html)

    def test_switcher_script_handles_prefix_only(self):
        js = open(settings.BASE_DIR / "static/js/i18n.js", encoding="utf-8").read()
        self.assertIn("(uz|ru|en)", js)
        self.assertNotIn("next=", js)


class SitemapTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.d = Direction.objects.create(name="Kiber", icon="it")

    def test_sitemap_has_alternates_for_each_url(self):
        root = ET.fromstring(self.client.get("/sitemap.xml").content)
        urls = root.findall("s:url", NS)
        self.assertTrue(urls)
        for u in urls:
            loc = u.find("s:loc", NS).text
            alts = {a.get("hreflang"): a.get("href") for a in u.findall("x:link", NS)}
            self.assertEqual(set(alts), {"uz", "ru", "en", "x-default"}, loc)
            self.assertIn(loc, alts.values())
            self.assertEqual(alts["x-default"], alts["uz"])
            self.assertTrue(all(a.startswith("http://testserver/") for a in alts.values()))
            # одна и та же страница: после префикса пути совпадают
            tails = {re.sub(r"^http://testserver/(uz|ru|en)", "", v) for v in alts.values()}
            self.assertEqual(len(tails), 1, loc)

    def test_robots(self):
        text = self.client.get("/robots.txt").content.decode()
        for lang in LANGS:
            self.assertIn(f"Disallow: /{lang}/exam-format.html", text)
        self.assertIn("Sitemap: http://testserver/sitemap.xml", text)
        self.assertNotIn("Disallow: /uz/\n", text)
