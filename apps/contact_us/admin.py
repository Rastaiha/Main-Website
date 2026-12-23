from smtplib import SMTPException
from django.contrib import admin, messages
from django.core.mail import send_mail
from django.utils import timezone
from django.conf import settings
from .models import UserFeedback


@admin.register(UserFeedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ["name", "type", "email", "submit_time", "handled", "answered_at"]
    search_fields = ["name", "text", "email"]
    list_filter = ["handled", "type", "submit_time"]
    readonly_fields = ["name", "type", "email", "text", "submit_time", "answered_at"]
    fields = [
        "name",
        "type",
        "email",
        "text",
        "submit_time",
        "handled",
        "answer",
        "answered_at",
    ]
    change_form_template = "admin/feedback.html"
    ordering = ["-submit_time"]

    def has_add_permission(self, request):
        return False

    def get_readonly_fields(self, request, obj=None):
        return self.readonly_fields + (["answer"] if obj and obj.answered_at else [])

    def save_model(self, request, obj, form, change):
        current = UserFeedback.objects.select_for_update().get(pk=obj.pk)
        if current.answered_at:
            obj.answer = current.answer
            obj.answered_at = current.answered_at
        elif "_reply" in request.POST:
            if not obj.answer.strip():
                self.message_user(request, "پاسخ خالی است.", level=messages.ERROR)
            elif settings.EMAIL_BACKEND.endswith("console.EmailBackend"):
                self.message_user(
                    request,
                    "ارسال در پیش‌نمایش غیرفعال است. پاسخ ذخیره شد.",
                    level=messages.WARNING,
                )
            else:
                try:
                    sent = send_mail(
                        "پاسخ رستا به پیام شما", obj.answer, None, [current.email]
                    )
                except (SMTPException, OSError, ValueError):
                    sent = 0
                if sent:
                    obj.handled = True
                    obj.answered_at = timezone.now()
                else:
                    self.message_user(
                        request,
                        "ارسال تأیید نشد. وضعیت ایمیل را پیش از تلاش دوباره بررسی کنید.",
                        level=messages.ERROR,
                    )
        super().save_model(request, obj, form, change)
