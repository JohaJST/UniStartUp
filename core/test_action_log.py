"""Журнал действий в админке: только superuser, только чтение, ссылки и каскад при удалении пользователя."""

from django.contrib.admin.models import ADDITION, CHANGE, DELETION, LogEntry
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse

from core.models import Lead

User = get_user_model()
LIST = "admin:admin_logentry_changelist"


class ActionLogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.root = User.objects.create_superuser("root", "r@x.uz", "pw")
        cls.staff = User.objects.create_user("staff", "s@x.uz", "pw", is_staff=True)
        cls.lead = Lead.objects.create(name="Иван", phone="+998901234567")
        ct = ContentType.objects.get_for_model(Lead)
        LogEntry.objects.log_actions(cls.staff.pk, [cls.lead], ADDITION, change_message="")
        LogEntry.objects.log_actions(cls.staff.pk, [cls.lead], CHANGE, change_message=[{"changed": {"fields": ["name"]}}])
        LogEntry.objects.create(user=cls.staff, content_type=ct, object_id="999", object_repr="Удалённый", action_flag=DELETION)

    def test_superuser_sees_log(self):
        self.client.force_login(self.root)
        r = self.client.get(reverse(LIST))
        self.assertContains(r, "Добавил")
        self.assertContains(r, "Изменил")
        self.assertContains(r, "Удалил")
        self.assertContains(r, reverse("admin:core_lead_change", args=[self.lead.pk]))
        self.assertContains(r, "Удалённый")

    def test_search_and_filters(self):
        self.client.force_login(self.root)
        self.assertContains(self.client.get(reverse(LIST), {"q": "staff"}), "Добавил")
        r = self.client.get(reverse(LIST), {"action_flag__exact": DELETION})
        self.assertContains(r, "Удалённый")
        self.assertNotContains(r, "Добавил")

    def test_other_staff_denied(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse(LIST)).status_code, 403)

    def test_read_only(self):
        self.client.force_login(self.root)
        entry = LogEntry.objects.first()
        self.assertEqual(self.client.get(reverse("admin:admin_logentry_add")).status_code, 403)
        r = self.client.get(reverse("admin:admin_logentry_change", args=[entry.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "deletelink")
        self.assertEqual(self.client.post(reverse("admin:admin_logentry_change", args=[entry.pk]), {}).status_code, 403)
        self.assertEqual(self.client.post(reverse("admin:admin_logentry_delete", args=[entry.pk]), {"post": "yes"}).status_code, 403)
        self.assertEqual(LogEntry.objects.filter(pk=entry.pk).count(), 1)

    def test_user_can_still_be_deleted(self):
        """Удаление пользователя не блокируется журналом (записи удаляются каскадом)."""
        self.client.force_login(self.root)
        url = reverse("admin:auth_user_delete", args=[self.staff.pk])
        self.assertNotContains(self.client.get(url), "Cannot delete")
        self.client.post(url, {"post": "yes"})
        self.assertFalse(User.objects.filter(pk=self.staff.pk).exists())
        self.assertFalse(LogEntry.objects.filter(object_repr="Удалённый").exists())
