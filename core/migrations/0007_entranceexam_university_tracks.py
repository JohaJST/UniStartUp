from django.db import migrations, models


def fk_to_m2m(apps, schema_editor):
    EntranceExam = apps.get_model("core", "EntranceExam")
    for exam in EntranceExam.objects.exclude(university_track=None):
        exam.university_tracks.add(exam.university_track_id)


def m2m_to_fk(apps, schema_editor):
    EntranceExam = apps.get_model("core", "EntranceExam")
    for exam in EntranceExam.objects.all():
        first = exam.university_tracks.first()
        if first is not None:
            exam.university_track_id = first.pk
            exam.save(update_fields=["university_track"])


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0006_lead_track"),
    ]

    operations = [
        # 1. временно разрешаем NULL у старого FK и убираем конфликт related_name
        migrations.AlterField(
            model_name="entranceexam",
            name="university_track",
            field=models.ForeignKey(
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name="+",
                to="core.universitytrack",
            ),
        ),
        # 2. новое M2M
        migrations.AddField(
            model_name="entranceexam",
            name="university_tracks",
            field=models.ManyToManyField(
                blank=True,
                help_text="Один экзамен (и его пробные тесты) может быть общим для нескольких программ.",
                related_name="entrance_exams",
                to="core.universitytrack",
                verbose_name="Программы",
            ),
        ),
        # 3. переносим данные
        migrations.RunPython(fk_to_m2m, m2m_to_fk),
        # 4. удаляем старый FK
        migrations.RemoveField(model_name="entranceexam", name="university_track"),
    ]
