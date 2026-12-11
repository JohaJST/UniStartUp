from django.db import models

from .base import TimeStampedModel


class Direction(TimeStampedModel):
    name = models.CharField(max_length=255)
    # employment_rate = models.DecimalField(
    #     max_digits=5,
    #     decimal_places=2,
    #     null=True,
    #     blank=True,
    # )
    # general_achievements = models.TextField(null=True, blank=True)
    logo = models.ImageField(upload_to="directions/logos/", max_length=255, null=True, blank=True)
    bg_img = models.ImageField(upload_to="directions/bg/", max_length=255, null=True, blank=True)
    desc = models.CharField(max_length=255, null=True, blank=True)
    jobs = models.CharField(max_length=255, null=True, blank=True)
    
    class Meta:
        db_table = "direction"
        verbose_name = "Направление"
        verbose_name_plural = "Направления"

    def __str__(self) -> str:
        return self.name


class University(TimeStampedModel):
    name = models.CharField(max_length=255)
    desc = models.TextField(null=True, blank=True)
    website_url = models.URLField(max_length=500, null=True, blank=True)
    logo = models.ImageField(upload_to="universities/logos/", max_length=255)
    bg = models.ImageField(upload_to="universities/bg/", max_length=255)
    location = models.CharField(max_length=255)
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
    statistics = models.TextField(null=True, blank=True)
    achievements = models.TextField(null=True, blank=True)
    bg_img = models.ImageField(upload_to="tracks/backgrounds/", max_length=255)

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