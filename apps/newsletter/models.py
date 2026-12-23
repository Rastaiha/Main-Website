import uuid

from django.db import models, transaction
from django.utils import timezone


class Subscriber(models.Model):
    class Meta:
        verbose_name = "مشترک"
        verbose_name_plural = "مشترکان"

    email = models.EmailField(verbose_name="ایمیل", unique=True)
    date_joint = models.DateTimeField(verbose_name="تاریخ عضویت", default=timezone.now)
    unique_id = models.UUIDField(default=uuid.uuid4, editable=False)
    unsubscribed = models.BooleanField(verbose_name="لغو عضویت", default=False)
    date_unsubscribed = models.DateTimeField(
        verbose_name="تاریخ لغو عضویت", null=True, blank=True
    )

    def __str__(self):
        return self.email


class EmailText(models.Model):
    class Meta:
        verbose_name = "خبرنامه"
        verbose_name_plural = "خبرنامه‌ها"

    subject = models.CharField(verbose_name="موضوع", max_length=100)
    text = models.TextField(verbose_name="متن", max_length=1000)
    link = models.URLField(verbose_name="لینک", max_length=400, null=True, blank=True)
    link_text = models.CharField(
        verbose_name="متن لینک", null=True, blank=True, max_length=100
    )
    scheduled_for = models.DateTimeField(
        "زمان ارسال به وقت تهران",
        null=True,
        blank=True,
        help_text="بعد از افزودن به صف، ارسال از این زمان شروع می‌شود. برای ارسال فوری خالی بگذارید.",
    )
    sent_at = models.DateTimeField("زمان ورود به صف", null=True, editable=False)
    archived = models.BooleanField(
        verbose_name="بایگانی شده", default=False, editable=False
    )

    def __str__(self):
        return self.subject

    @transaction.atomic
    def enqueue(self):
        changed = EmailText.objects.filter(
            pk=self.pk, sent_at=None, archived=False
        ).update(sent_at=timezone.now())
        if not changed:
            return False
        ids = Subscriber.objects.filter(unsubscribed=False).values_list("pk", flat=True)
        if not ids.exists():
            EmailText.objects.filter(pk=self.pk).update(sent_at=None)
            return False
        Delivery.objects.bulk_create(
            [Delivery(issue=self, recipient_id=pk) for pk in ids], batch_size=500
        )
        return True


class Delivery(models.Model):
    issue = models.ForeignKey(
        EmailText, verbose_name="خبرنامه", on_delete=models.CASCADE
    )
    recipient = models.ForeignKey(
        Subscriber, verbose_name="گیرنده", on_delete=models.CASCADE
    )
    started_at = models.DateTimeField(
        verbose_name="شروع ارسال", null=True, editable=False
    )
    status = models.CharField(
        verbose_name="وضعیت",
        choices=[
            ("pending", "در صف"),
            ("sending", "در حال ارسال"),
            ("review", "نیازمند بررسی"),
            ("skipped", "لغو شده"),
            ("sent", "ارسال شده"),
            ("failed", "ناموفق"),
        ],
        max_length=16,
        default="pending",
        db_index=True,
    )

    class Meta:
        verbose_name = "گزارش ارسال"
        verbose_name_plural = "گزارش ارسال"
        constraints = [
            models.UniqueConstraint(
                fields=["issue", "recipient"], name="issue_recipient"
            )
        ]
