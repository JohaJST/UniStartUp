from django.db import models

from core.validators import IMAGE_VALIDATORS

from .base import TimeStampedModel


class Direction(TimeStampedModel):
    name = models.CharField(max_length=255)
    class Category(models.TextChoices):
        TECHNICAL = "texnik", "Технические"
        EXACT = "aniq", "Точные науки (IT)"
        ART = "sanat", "Искусство и архитектура"
        HUMANITIES = "gumanitar", "Экономика и гуманитарные"
        MEDICINE = "tibbiyot", "Медицина"

    class Icon(models.TextChoices):
        ENGINEERING = "engineering", "Инженерия"
        ARCHITECTURE = "architecture", "Архитектура и дизайн"
        IT = "it", "IT"
        FINANCE = "finance", "Экономика и финансы"
        MEDICINE = "medicine", "Медицина"
        LAW = "law", "Право"
        LANGUAGES = "languages", "Языки"
        BUSINESS = "business", "Бизнес и менеджмент"
        MATH = "math", "Математика"
        CHEMISTRY = "chemistry", "Химия"
        BIOLOGY = "biology", "Биология"
        HISTORY = "history", "История"
        GEOGRAPHY = "geography", "География и туризм"
        ENGLISH = "english", "Педагогика и английский"

    logo = models.ImageField(upload_to="directions/logos/", max_length=255, null=True, blank=True, validators=IMAGE_VALIDATORS)
    bg_img = models.ImageField(upload_to="directions/bg/", max_length=255, null=True, blank=True, validators=IMAGE_VALIDATORS)
    short_desc = models.CharField("Слоган", max_length=255, null=True, blank=True)
    desc = models.TextField(null=True, blank=True)
    category = models.CharField("Категория", max_length=20, choices=Category.choices, default=Category.TECHNICAL)
    icon = models.CharField("Иконка", max_length=30, choices=Icon.choices, default=Icon.IT)

    class Meta:
        db_table = "direction"
        verbose_name = "Направление"
        verbose_name_plural = "Направления"

    def __str__(self) -> str:
        return self.name


class DirectionJob(TimeStampedModel):
    direction = models.ForeignKey(
        Direction,
        on_delete=models.CASCADE,
        related_name="jobs",
        verbose_name="Направление",
    )
    name = models.CharField("Профессия", max_length=255)
    order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        db_table = "direction_job"
        verbose_name = "Профессия направления"
        verbose_name_plural = "Профессии направления"
        ordering = ("direction", "order", "id")

    def __str__(self) -> str:
        return self.name


class University(TimeStampedModel):
    name = models.CharField(max_length=255)
    short_name = models.CharField("Короткое название", max_length=50, null=True, blank=True)
    desc = models.TextField(null=True, blank=True)
    website_url = models.URLField(max_length=500, null=True, blank=True)
    logo = models.ImageField(upload_to="universities/logos/", max_length=255, null=True, blank=True, validators=IMAGE_VALIDATORS)
    bg = models.ImageField(upload_to="universities/bg/", max_length=255, null=True, blank=True, validators=IMAGE_VALIDATORS)
    country = models.CharField("Страна", max_length=255, null=True, blank=True)
    location = models.CharField(max_length=255)
    students_count = models.PositiveIntegerField("Студентов", null=True, blank=True)
    # kvota = models.IntegerField(default=0)
    # applications = models.IntegerField(default=0)
    phone = models.CharField(max_length=255, null=True, blank=True)
    
    class Meta:
        db_table = "university"
        verbose_name = "Университет"
        verbose_name_plural = "Университеты"

    def __str__(self) -> str:
        return self.name


class Faculty(TimeStampedModel):
    university = models.ForeignKey(
        University,
        on_delete=models.CASCADE,
        related_name="faculties",
        verbose_name="Университет",
    )
    name = models.CharField("Название", max_length=255)
    desc = models.TextField("Описание", null=True, blank=True)
    order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        db_table = "faculty"
        verbose_name = "Факультет"
        verbose_name_plural = "Факультеты"
        ordering = ("university", "order", "name")
        constraints = [
            models.UniqueConstraint(
                fields=("university", "name"),
                name="uniq_faculty_name_per_university",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.university.name} — {self.name}"


class UniversityTrack(TimeStampedModel):
    university = models.ForeignKey(
        University,
        on_delete=models.CASCADE,
        related_name="tracks",
    )
    faculty = models.ForeignKey(
        Faculty,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tracks",
        verbose_name="Факультет",
    )
    direction = models.ForeignKey(
        Direction,
        on_delete=models.PROTECT,
        related_name="tracks",
    )
    track_name = models.CharField(max_length=255)
    desc = models.TextField(null=True, blank=True)
    foundation_years = models.PositiveSmallIntegerField(null=True, blank=True)
    bachelor_years = models.PositiveSmallIntegerField()
    bg_img = models.ImageField(upload_to="tracks/backgrounds/", max_length=255, validators=IMAGE_VALIDATORS)

    subjects = models.ManyToManyField(
        "core.Subject",
        through="core.TrackSubject",
        related_name="university_tracks",
    )

    class Meta:
        db_table = "university_track"
        verbose_name = "Программа обучения"
        verbose_name_plural = "Программы обучения"

    def __str__(self) -> str:
        return f"{self.university.name} — {self.track_name}"