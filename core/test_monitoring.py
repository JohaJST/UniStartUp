"""Sentry и Umami: выключены по умолчанию, не отправляют персональные данные."""

from django.test import TestCase, override_settings

from src.monitoring import before_send, umami_origins, scrub


class SentryScrubTests(TestCase):
    def test_before_send_removes_body_cookies_user_and_pii(self):
        event = {
            "request": {
                "url": "https://unigo.uz/api/lead/",
                "data": {"name": "Али", "phone": "+998901234567"},
                "cookies": {"__Host-sessionid": "abc"},
                "query_string": "phone=998901234567",
                "headers": {"Cookie": "x=1", "X-CSRFToken": "t", "Accept": "text/html"},
            },
            "user": {"ip_address": "1.2.3.4"},
            "exception": {"values": [{"value": "bad phone +998 90 123-45-67 for a@b.uz"}]},
        }
        out = before_send(event, {})
        self.assertNotIn("data", out["request"])
        self.assertNotIn("cookies", out["request"])
        self.assertNotIn("query_string", out["request"])
        self.assertNotIn("user", out)
        self.assertEqual(out["request"]["headers"]["Cookie"], "[Filtered]")
        self.assertEqual(out["request"]["headers"]["X-CSRFToken"], "[Filtered]")
        self.assertEqual(out["request"]["headers"]["Accept"], "text/html")
        message = out["exception"]["values"][0]["value"]
        self.assertNotIn("998", message)
        self.assertNotIn("a@b.uz", message)

    def test_scrub_keeps_ordinary_values(self):
        self.assertEqual(scrub({"status": 500, "path": "/directions/"}), {"status": 500, "path": "/directions/"})


class SentryDisabledByDefaultTests(TestCase):
    def test_no_dsn_in_tests(self):
        from django.conf import settings
        import sentry_sdk

        self.assertEqual(settings.SENTRY_DSN, "")
        self.assertFalse(sentry_sdk.is_initialized())


class UmamiTests(TestCase):
    def test_origins_for_cloud_and_self_hosted(self):
        self.assertEqual(
            umami_origins("https://cloud.umami.is/script.js"),
            ("https://cloud.umami.is", "https://api-gateway.umami.is"),
        )
        self.assertEqual(
            umami_origins("https://stats.unigo.uz/script.js"),
            ("https://stats.unigo.uz", "https://stats.unigo.uz"),
        )
        self.assertEqual(umami_origins("http://insecure.example/script.js"), ("", ""))
        self.assertEqual(umami_origins("not a url"), ("", ""))

    def test_script_absent_when_disabled(self):
        html = self.client.get("/uz/").content.decode()
        self.assertNotIn("umami", html.lower().replace("static/js/analytics.js", ""))
        self.assertIn("js/analytics.js", html)

    @override_settings(UMAMI_ENABLED=True, UMAMI_WEBSITE_ID="11111111-2222-3333-4444-555555555555",
                       UMAMI_SCRIPT_URL="https://cloud.umami.is/script.js")
    def test_script_present_when_enabled(self):
        html = self.client.get("/uz/").content.decode()
        self.assertIn('src="https://cloud.umami.is/script.js"', html)
        self.assertIn('data-website-id="11111111-2222-3333-4444-555555555555"', html)
        self.assertIn('data-do-not-track="true"', html)

    def test_no_phone_or_name_in_tracking_code(self):
        from pathlib import Path
        from django.conf import settings

        js = (Path(settings.BASE_DIR) / "static/js/prep-landing.js").read_text(encoding="utf-8")
        for line in js.splitlines():
            if "QBTrack(" in line:
                self.assertNotIn("phone", line)
                self.assertNotIn("name", line)
