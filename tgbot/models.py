from django.conf import settings
from django.db import models


class TelegramAdmin(models.Model):
    """Чат Telegram, привязанный к суперпользователю после входа по логину и паролю."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="telegram_chats", verbose_name="Пользователь")
    chat_id = models.BigIntegerField("ID чата", unique=True)
    tg_username = models.CharField("Username в Telegram", max_length=64, blank=True)
    created_at = models.DateTimeField("Вошёл", auto_now_add=True)

    class Meta:
        db_table = "telegram_admin"
        verbose_name = "Админ в Telegram"
        verbose_name_plural = "Админы в Telegram"

    def __str__(self) -> str:
        return f"{self.user} (чат {self.chat_id})"


class LeadNotification(models.Model):
    """Отметка «заявка уже отправлена админам»: не даёт слать одно уведомление дважды."""

    lead = models.OneToOneField("core.Lead", on_delete=models.CASCADE, related_name="telegram_notification")
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "telegram_lead_notification"
