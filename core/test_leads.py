"""Заявки /api/lead/: валидация, нормализация, ловушка, токен, ограничения, дубли."""

import json
import time

from django.core import mail, signing
from django.core.cache import cache
from django.test import Client, SimpleTestCase, TestCase, override_settings

from core import leads
from core.models import Lead


def old_token(age=60):
    return signing.dumps({"t": int(time.time()) - age}, salt=leads.SALT)


class CleanersTests(SimpleTestCase):
    def test_phone_accepts_only_spaced_format(self):
        self.assertEqual(leads.clean_phone("+998 99 777 33 44"), "+998 99 777 33 44")

    def test_phone_rejects(self):
        for bad in ["", "abc", "123", "+998", "+998 ", "+998 99 777 33 4", "+998 99 777 33 444",
                    "+998901234567", "998 99 777 33 44", "99 777 33 44", "+998 90 123-45-67", "+998  99 777 33 44",
                    "+998 99 777 33 44 ", " +998 99 777 33 44", "+998 99 777 33 44\n", "+998 99 777 33 4x",
                    "+998 99 777 33 4a", "+998 ٩٩ ٧٧٧ ٣٣ ٤٤", "+998 ९९ ७७७ ३३ ४४", "+９９８ 99 777 33 44",
                    "+1 415 555 26 71", "++998 99 777 33 44", "<script>", "+998 99 777 33 44; DROP TABLE",
                    None, 998901234567, ["+998 99 777 33 44"], "9" * 41]:
            with self.assertRaises(leads.LeadError, msg=repr(bad)):
                leads.clean_phone(bad)

    def test_name_ok(self):
        for raw, want in {"Жавохир": "Жавохир", "  O'tkir   Ali ": "O'tkir Ali", "Anne-Marie O.": "Anne-Marie O.",
                          "Ali​\x00bek": "Alibek"}.items():
            self.assertEqual(leads.clean_name(raw), want)

    def test_name_rejects(self):
        for bad in ["", "A", " ", "<script>alert(1)</script>", "=cmd|' /C calc'!A0", "+998901234567", "123", "Ali\nBek<",
                    "a" * 101, "_Ali", "Ali_", None, 5, {"a": 1}, "Ali; DROP TABLE lead"]:
            try:
                got = leads.clean_name(bad)
            except leads.LeadError:
                continue
            # перевод строки/нулевые символы допустимо вычистить, но опасные символы пройти не должны
            self.assertNotRegex(got, r"[<>=;|+\x00-\x1f]", repr(bad))

    def test_track(self):
        self.assertEqual(leads.clean_track("Turin"), "Turin")
        self.assertIsNone(leads.clean_track("<b>x</b>"))
        self.assertIsNone(leads.clean_track("x" * 51))
        self.assertIsNone(leads.clean_track(None))

    def test_token(self):
        self.assertEqual(leads.check_token(old_token(60)), "ok")
        self.assertEqual(leads.check_token(leads.make_token()), "fast")
        self.assertEqual(leads.check_token("garbage"), "bad")
        self.assertEqual(leads.check_token(old_token(13 * 3600)), "bad")
        self.assertEqual(leads.check_token(signing.dumps({"t": 1}, salt="other")), "bad")
        self.assertEqual(leads.check_token(None), "bad")


class LeadApiTests(TestCase):
    def setUp(self):
        cache.clear()
        self.c = Client()

    def post(self, data=None, client=None, **extra):
        payload = {"name": "Javohir", "phone": "+998 90 123 45 67", "track": "Turin", "website": "", "token": old_token()}
        payload.update(data or {})
        return (client or self.c).post("/api/lead/", data=json.dumps(payload), content_type="application/json", **extra)

    def test_creates_normalized_lead(self):
        r = self.post()
        self.assertEqual(r.status_code, 201)
        lead = Lead.objects.get()
        self.assertEqual((lead.name, lead.phone, lead.track), ("Javohir", "+998 90 123 45 67", "Turin"))

    def test_rejects_other_phone_formats_and_symbols(self):
        for bad in ["+998901234567", "90 123 45 67", "+998 90 123 45 6a", "+998 ٩٠ ١٢٣ ٤٥ ٦٧", "+998 90 123-45-67", "+998 90 123 45 67 "]:
            cache.clear()
            r = self.post({"phone": bad})
            self.assertEqual((r.status_code, r.json().get("error")), (400, "phone"), bad)
        self.assertEqual(Lead.objects.count(), 0)

    def test_duplicate_uses_stored_format(self):
        self.post()
        self.post()
        self.assertEqual(list(Lead.objects.values_list("phone", flat=True)), ["+998 90 123 45 67"])

    def test_bad_track_is_dropped_not_error(self):
        self.assertEqual(self.post({"track": "<b>"}).status_code, 201)
        self.assertIsNone(Lead.objects.get().track)

    def test_validation_errors(self):
        for data, code in (({"name": "<b>x</b>"}, "name"), ({"name": ""}, "name"), ({"phone": "12"}, "phone"),
                           ({"phone": "abc"}, "phone"), ({"name": 5}, "name"), ({"phone": None}, "phone")):
            cache.clear()
            r = self.post(data)
            self.assertEqual(r.status_code, 400, data)
            self.assertEqual(r.json()["error"], code)
        self.assertEqual(Lead.objects.count(), 0)

    def test_honeypot_looks_like_success_but_saves_nothing(self):
        r = self.post({"website": "http://spam.example"})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json(), {"ok": True})
        self.assertEqual(Lead.objects.count(), 0)

    def test_token_required_and_checked(self):
        self.assertEqual(self.post({"token": ""}).status_code, 400)
        self.assertEqual(self.post({"token": "bad"}).status_code, 400)
        self.assertEqual(self.post({"token": old_token(13 * 3600)}).status_code, 400)
        self.assertEqual(Lead.objects.count(), 0)

    def test_too_fast_submit_is_dropped_silently(self):
        r = self.post({"token": leads.make_token()})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Lead.objects.count(), 0)

    def test_duplicate_within_day_not_stored_twice(self):
        self.assertEqual(self.post().status_code, 201)
        self.assertEqual(self.post({"name": "Other"}).status_code, 201)
        self.assertEqual(Lead.objects.count(), 1)

    def test_rate_limit_per_ip(self):
        codes = [self.post({"phone": f"+998 90 111 22 {i:02d}"}).status_code for i in range(7)]
        self.assertEqual(codes[:5], [201] * 5)
        self.assertEqual(codes[5:], [429, 429])
        self.assertEqual(Lead.objects.count(), 5)
        self.assertIn("Retry-After", self.post())

    def test_rate_limit_is_per_ip(self):
        for i in range(5):
            self.post({"phone": f"+998 90 111 22 {i:02d}"})
        self.assertEqual(self.post({"phone": "+998 90 333 44 55"}).status_code, 429)
        other = self.post({"phone": "+998 90 333 44 55"}, REMOTE_ADDR="10.9.9.9")
        self.assertEqual(other.status_code, 201)

    def test_x_forwarded_for_not_trusted_without_proxy(self):
        for i in range(5):
            self.post({"phone": f"+998 90 111 22 {i:02d}"}, HTTP_X_FORWARDED_FOR=f"1.2.3.{i}")
        r = self.post({"phone": "+998 90 333 44 55"}, HTTP_X_FORWARDED_FOR="9.9.9.9")
        self.assertEqual(r.status_code, 429)       # подмена заголовка лимит не обходит

    def test_content_type_and_size(self):
        r = self.c.post("/api/lead/", data="name=a&phone=b", content_type="application/x-www-form-urlencoded")
        self.assertEqual(r.status_code, 415)
        r = self.c.post("/api/lead/", data=json.dumps({"name": "A" * 5000}), content_type="application/json")
        self.assertEqual(r.status_code, 413)
        r = self.c.generic("POST", "/api/lead/", "", content_type="application/json")
        self.assertIn(r.status_code, (400, 415))

    def test_bad_json(self):
        for body in ("{", "[]", '"x"', "null", "\xff\xfe"):
            r = self.c.post("/api/lead/", data=body, content_type="application/json")
            self.assertEqual(r.status_code, 400, body)

    def test_get_not_allowed(self):
        self.assertEqual(self.c.get("/api/lead/").status_code, 405)

    def test_csrf_enforced(self):
        c = Client(enforce_csrf_checks=True)
        self.assertEqual(self.post(client=c).status_code, 403)
        page = c.get("/uz/prep-course.html")
        self.assertEqual(page.status_code, 200)

    def test_page_has_form_token_and_honeypot(self):
        html = self.c.get("/uz/prep-course.html").content.decode()
        self.assertIn('id="lpLeadToken"', html)
        self.assertIn('name="website"', html)
        token = html.split('id="lpLeadToken" value="')[1].split('"')[0]
        self.assertEqual(leads.check_token(token), "fast")

    @override_settings(LEAD_NOTIFY_EMAILS=["boss@example.com"], EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_notification_email(self):
        self.post()
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["boss@example.com"])
        self.assertIn("+998 90 123 45 67", mail.outbox[0].body)

    @override_settings(LEAD_NOTIFY_EMAILS=["boss@example.com"], EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
                       EMAIL_HOST="127.0.0.1", EMAIL_PORT=1, EMAIL_TIMEOUT=1)
    def test_mail_failure_does_not_lose_lead(self):
        self.assertEqual(self.post().status_code, 201)
        self.assertEqual(Lead.objects.count(), 1)

    def test_no_personal_data_in_logs(self):
        with self.assertLogs("core.leads", level="INFO") as cm:
            self.post({"name": "Secret Person", "phone": "+998 90 777 66 55"})
        text = "\n".join(cm.output)
        self.assertNotIn("Secret", text)
        self.assertNotIn("7776655", text)

    def test_stored_name_is_not_html(self):
        self.post({"name": "<script>alert(1)</script>"})
        self.assertEqual(Lead.objects.count(), 0)
