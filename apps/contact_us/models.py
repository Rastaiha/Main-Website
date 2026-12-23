from django.db import models


class UserFeedback(models.Model):
    class Meta:
        verbose_name = "پیام"
        verbose_name_plural = "پیام‌های دریافتی"

    type_choices = (
        ("student", "دانش آموز"),
        ("teacher", "آموزگار"),
        ("parent", "پدر یا مادر"),
        ("other", "دیگر"),
    )
    handled = models.BooleanField("رسیدگی شده", default=False)
    answer = models.TextField(
        "پاسخ به فرستنده",
        blank=True,
        help_text="ذخیره، پاسخ را پیش‌نویس نگه می‌دارد. برای ارسال از دکمهٔ جداگانه استفاده کنید.",
    )
    answered_at = models.DateTimeField("زمان پاسخ", null=True, editable=False)
    name = models.CharField(verbose_name="نام", max_length=100)
    text = models.TextField(verbose_name="متن", max_length=200, null=False, blank=False)
    email = models.EmailField(verbose_name="ایمیل", null=False, blank=False)
    type = models.CharField(
        verbose_name="نوع مخاطب",
        max_length=200,
        null=False,
        blank=False,
        choices=type_choices,
    )
    submit_time = models.DateTimeField(verbose_name="زمان دریافت", auto_now_add=True)

    def __str__(self):
        return str(self.submit_time) + " - " + self.type
