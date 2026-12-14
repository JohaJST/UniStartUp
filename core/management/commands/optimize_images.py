"""Конвертация уже загруженных JPEG/PNG в WebP (новые загрузки конвертируются сами, см. core/imaging.py).

  python manage.py optimize_images --dry-run          # только отчёт, ничего не меняет
  python manage.py optimize_images                    # конвертирует, старые файлы остаются на диске
  python manage.py optimize_images --delete-old       # и удаляет старые файлы после смены пути в БД
"""

from django.apps import apps
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile

from core.fields import UploadImageField
from core.imaging import optimize_image


class Command(BaseCommand):
    help = "Конвертирует загруженные JPEG/PNG в WebP и обновляет пути в БД."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="показать, что изменится, ничего не записывая")
        parser.add_argument("--delete-old", action="store_true", help="удалить старые файлы (по умолчанию остаются)")

    def handle(self, *args, dry_run=False, delete_old=False, **opts):
        total_before = total_after = converted = 0
        for model in apps.get_models():
            for field in model._meta.get_fields():
                if not isinstance(field, UploadImageField):
                    continue
                for obj in model._default_manager.exclude(**{field.name: ""}).exclude(**{f"{field.name}__isnull": True}):
                    f = getattr(obj, field.name)
                    if not f.name or not f.storage.exists(f.name):
                        continue
                    try:
                        with f.storage.open(f.name, "rb") as fh:
                            raw = fh.read()
                    except OSError as e:
                        self.stderr.write(f"{model.__name__}#{obj.pk}.{field.name}: не прочитан ({e})")
                        continue
                    res = optimize_image(f.name, raw, prefer_lossless="logo" in field.upload_to)
                    if not res.changed:
                        continue
                    converted += 1
                    total_before += len(raw)
                    total_after += len(res.data)
                    self.stdout.write(
                        f"{model.__name__}#{obj.pk}.{field.name}: {f.name} {len(raw)//1024}K -> .webp {len(res.data)//1024}K ({res.mode})"
                    )
                    if dry_run:
                        continue
                    old = f.name
                    new = f.storage.save(
                        field.generate_filename(obj, res.name.rsplit("/", 1)[-1]), ContentFile(res.data)
                    )
                    model._default_manager.filter(pk=obj.pk).update(**{field.name: new})  # без save(): updated_at не трогаем
                    if delete_old and old != new:
                        f.storage.delete(old)
        saved = (total_before - total_after) // 1024
        self.stdout.write(
            f"{'[dry-run] ' if dry_run else ''}Файлов: {converted}, было {total_before//1024}K, стало {total_after//1024}K, экономия {saved}K."
        )
