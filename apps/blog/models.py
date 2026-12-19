from django.db import models
from django_jalali.db import models as jmodels
from tinymce.models import HTMLField

from Rasta_Web.utils import validate_image_size, validate_square_image


class Category(models.Model):
    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"

    title = models.CharField(
        verbose_name="عنوان", max_length=100, null=False, blank=False
    )
    url = models.CharField(
        verbose_name="نشانی دسته‌بندی",
        max_length=20,
        null=False,
        blank=False,
        unique=True,
    )

    def __str__(self):
        return self.title


class BlogPost(models.Model):
    class Meta:
        verbose_name = "نوشته"
        verbose_name_plural = "نوشته‌ها"

    objects = jmodels.jManager()
    photo = models.ImageField(
        verbose_name="تصویر",
        upload_to="blog/",
        null=True,
        blank=True,
        help_text="برای نمایش بهتر در سایت، باید نسبت ابعاد تصویر بین ۰.۸ تا ۱.۲ باشد.",
        validators=[validate_image_size, validate_square_image],
    )
    title = models.CharField(
        verbose_name="عنوان", max_length=70, null=False, blank=False
    )
    publish_date = jmodels.jDateTimeField(
        verbose_name="تاریخ انتشار", auto_now_add=True
    )
    summary = models.TextField(
        verbose_name="خلاصه", max_length=100, null=False, blank=False
    )
    text = HTMLField(verbose_name="متن", null=False, blank=False)
    categories = models.ManyToManyField(
        Category, verbose_name="دسته‌بندی‌ها", related_name="blog_posts"
    )

    def __str__(self):
        return self.title


class Comment(models.Model):
    class Meta:
        verbose_name = "دیدگاه"
        verbose_name_plural = "دیدگاه‌ها"

    text = models.TextField(verbose_name="متن", max_length=500, null=False, blank=False)
    author_name = models.CharField(
        verbose_name="نام نویسنده", max_length=100, null=False, blank=False
    )
    email = models.EmailField(
        verbose_name="ایمیل",
    )
    date_time = jmodels.jDateTimeField(verbose_name="تاریخ ثبت", auto_now_add=True)
    show = models.BooleanField(
        verbose_name="نمایش در سایت", null=False, blank=False, default=True
    )
    post = models.ForeignKey(BlogPost, verbose_name="نوشته", on_delete=models.CASCADE)

    def __str__(self):
        return "post number" + str(self.post.id) + " -  " + str(self.id)


class Reply(models.Model):
    class Meta:
        verbose_name = "پاسخ"
        verbose_name_plural = "پاسخ‌ها"

    text = models.TextField(verbose_name="متن", max_length=500, null=False, blank=False)
    author_name = models.CharField(
        verbose_name="نام نویسنده", max_length=100, null=False, blank=False
    )
    email = models.EmailField(
        verbose_name="ایمیل",
    )
    date_time = jmodels.jDateTimeField(verbose_name="تاریخ ثبت", auto_now_add=True)
    show = models.BooleanField(
        verbose_name="نمایش در سایت", null=False, blank=False, default=True
    )
    is_admin_reply = models.BooleanField(
        verbose_name="پاسخ مدیر", null=False, blank=False, default=False
    )
    comment = models.ForeignKey(
        Comment, verbose_name="دیدگاه", on_delete=models.CASCADE
    )

    def __str__(self):
        return (
            "post number"
            + str(self.comment.post.id)
            + " - comment "
            + str(self.comment.id)
            + " - "
            + str(self.id)
        )
