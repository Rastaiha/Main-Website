from django.db import models
from tinymce.models import HTMLField


class HomepageData(models.Model):
    class Meta:
        verbose_name = "معرفی رستا"
        verbose_name_plural = "معرفی رستا"

    intro = HTMLField(
        verbose_name="متن معرفی",
    )
    video_url = models.URLField(verbose_name="لینک ویدئو", null=True, blank=True)

    def __str__(self):
        return f"معرفی رستا (نسخهٔ {self.pk})"


class UpcomingEvent(models.Model):
    class Meta:
        verbose_name = "رویداد ویژه"
        verbose_name_plural = "رویداد ویژه"

    poster = models.ImageField(verbose_name="پوستر", null=False, blank=False)
    intro = HTMLField(
        verbose_name="متن معرفی",
    )
    title = models.CharField(
        verbose_name="عنوان", max_length=100, null=False, blank=False
    )
    button_link = models.URLField(verbose_name="لینک دکمه", null=False, blank=False)
    button_name = models.CharField(
        verbose_name="متن دکمه", null=False, blank=False, max_length=50
    )
    show_on_homepage = models.BooleanField(
        verbose_name="نمایش در صفحهٔ اصلی", default=True, null=False, blank=False
    )

    def __str__(self):
        return self.title


class DailyCount(models.Model):
    day = models.DateField()
    section = models.CharField(max_length=32)
    count = models.PositiveBigIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["day", "section"], name="daily_section_count"
            )
        ]


class FormWindow(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    window = models.PositiveBigIntegerField(db_index=True)
    count = models.PositiveIntegerField(default=0)
