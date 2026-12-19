from django.db import models
from django_jalali.db import models as jmodels
from tinymce.models import HTMLField

from Rasta_Web.utils import validate_image_size


def validate_kamva(url):
    from urllib.parse import urlsplit
    from django.core.exceptions import ValidationError

    address = urlsplit(url)
    host = address.hostname or ""
    if (
        address.scheme != "https"
        or address.username is not None
        or not (host == "kamva.academy" or host.endswith(".kamva.academy"))
    ):
        raise ValidationError("لینک رویداد را از https://kamva.academy وارد کنید.")


class Event(models.Model):
    class Meta:
        verbose_name = "رویداد"
        verbose_name_plural = "رویدادها"

    kamva_url = models.URLField(
        "لینک رویداد در کاموا",
        blank=True,
        max_length=500,
        validators=[validate_kamva],
        help_text="برای برداشتن دکمهٔ کاموا این فیلد را خالی بگذارید.",
    )
    name = models.CharField(verbose_name="نام", max_length=200, null=False, blank=False)
    poster = models.ImageField(
        verbose_name="پوستر",
        upload_to="event_posters/",
        null=False,
        blank=True,
        validators=[validate_image_size],
    )
    month_only = models.BooleanField("نمایش فقط ماه و سال", default=False)
    summary = models.TextField(verbose_name="خلاصه", null=True, blank=True)
    teaser_link = models.URLField(
        verbose_name="لینک ویدئوی معرفی", null=True, blank=True
    )
    description = HTMLField(verbose_name="شرح رویداد", null=False, blank=False)
    location = models.CharField(
        verbose_name="محل برگزاری", max_length=100, null=False, blank=False
    )
    date = jmodels.jDateTimeField(verbose_name="زمان برگزاری", null=False, blank=False)

    def __str__(self):
        return self.name


class EventPhoto(models.Model):
    class Meta:
        verbose_name = "عکس رویداد"
        verbose_name_plural = "عکس‌های رویدادها"

    home_order = models.PositiveSmallIntegerField(
        "اولویت در صفحهٔ اصلی",
        null=True,
        blank=True,
        help_text="عدد کوچک‌تر زودتر نمایش داده می‌شود. برای حذف از نمایش ویژه خالی بگذارید.",
    )
    photo = models.ImageField(
        verbose_name="تصویر",
        upload_to="event_photos/",
        null=False,
        blank=False,
        validators=[validate_image_size],
    )
    event = models.ForeignKey(Event, verbose_name="رویداد", on_delete=models.CASCADE)
    caption = models.CharField(
        verbose_name="توضیح تصویر", max_length=300, null=True, blank=True
    )

    def __str__(self):
        return str(self.event) + " - " + str(self.photo.name)
