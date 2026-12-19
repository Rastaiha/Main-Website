from django.db import models


class Term(models.Model):
    class Meta:
        verbose_name = "دوره"
        verbose_name_plural = "دوره‌ها"

    name = models.CharField(verbose_name="نام", max_length=100, blank=False, null=False)
    start = models.DateField(verbose_name="شروع دوره", null=True, blank=True)
    end = models.DateField(verbose_name="پایان دوره", null=True, blank=True)

    def __str__(self):
        return self.name


class RastaMember(models.Model):
    class Meta:
        verbose_name = "عضو"
        verbose_name_plural = "اعضا"

    name = models.CharField(verbose_name="نام", max_length=100, blank=False, null=False)
    education = models.CharField(
        verbose_name="تحصیلات", max_length=200, blank=False, null=False
    )
    role = models.CharField(
        verbose_name="مسئولیت", max_length=100, blank=True, null=True
    )
    photo_visible = models.ImageField(verbose_name="عکس اصلی", null=False, blank=False)
    photo_hidden = models.ImageField(verbose_name="عکس دوم", null=True, blank=True)
    term = models.ForeignKey(
        Term, verbose_name="دوره", on_delete=models.CASCADE, related_name="members"
    )

    def __str__(self):
        if self.role:
            return self.name + " - " + self.role
        return self.name
