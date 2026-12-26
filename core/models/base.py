from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SeedRefMixin(models.Model):
    """Метка записи из seed (ref в JSON). Нужна, чтобы load_unigo_seed находил запись
    даже после того, как админ изменил её текст, и не создавал дубликат."""

    seed_ref = models.CharField(max_length=64, null=True, blank=True, unique=True, editable=False)

    class Meta:
        abstract = True
