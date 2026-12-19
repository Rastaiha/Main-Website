import secrets

from django.db import models


class Shortener(models.Model):
    class Meta:
        verbose_name = "لینک کوتاه"
        verbose_name_plural = "لینک‌های کوتاه"

    main_url = models.URLField(verbose_name="نشانی مقصد", unique=True)
    shortened_url = models.CharField(
        verbose_name="نشانی کوتاه", max_length=30, unique=True, null=True, blank=True
    )
    clicks = models.IntegerField(verbose_name="تعداد کلیک", default=0)
    created_at = models.DateTimeField(verbose_name="تاریخ ایجاد", auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.shortened_url:
            self.shortened_url = secrets.token_urlsafe(8)

        return super().save(*args, **kwargs)
