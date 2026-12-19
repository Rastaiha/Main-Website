import uuid
from django.contrib import admin
from django.utils import timezone

from .models import Delivery, EmailText, Subscriber


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ["email", "date_joint", "unsubscribed"]
    list_filter = ["unsubscribed"]
    search_fields = ["email"]
    readonly_fields = ["date_joint", "date_unsubscribed"]

    def save_model(self, request, obj, form, change):
        if "unsubscribed" in form.changed_data:
            obj.date_unsubscribed = timezone.now() if obj.unsubscribed else None
            if not obj.unsubscribed:
                obj.unique_id = uuid.uuid4()
        super().save_model(request, obj, form, change)
        if obj.unsubscribed:
            Delivery.objects.filter(
                recipient=obj, status__in=["pending", "failed"]
            ).update(status="skipped")


@admin.register(EmailText)
class IssueAdmin(admin.ModelAdmin):
    list_display = ["subject", "scheduled_for", "sent_at", "archived"]
    actions = ["queue", "cancel"]

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if "scheduled_for" in form.base_fields:
            form.base_fields[
                "scheduled_for"
            ].label = "زمان ارسال (تاریخ میلادی، ساعت تهران)"
        return form

    @admin.action(description="لغو ارسال‌های باقیمانده", permissions=["change"])
    def cancel(self, request, queryset):
        count = Delivery.objects.filter(
            issue__in=queryset, status__in=["pending", "failed"]
        ).update(status="skipped")
        self.message_user(request, f"{count} ارسال لغو شد.")

    def get_readonly_fields(self, request, obj=None):
        return (
            ["subject", "text", "link", "link_text", "scheduled_for"]
            if obj and (obj.sent_at or obj.archived)
            else []
        )

    @admin.action(
        description="افزودن پیش‌نویس‌های انتخابی به صف ارسال", permissions=["change"]
    )
    def queue(self, request, queryset):
        count = sum(issue.enqueue() for issue in queryset)
        self.message_user(request, f"{count} خبرنامه به صف اضافه شد.")


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ["issue", "recipient", "status", "started_at"]
    list_filter = ["status", "issue"]
    readonly_fields = ["issue", "recipient", "status", "started_at"]
    actions = ["retry", "confirm_sent", "confirm_unsent"]

    @admin.action(
        description="تأیید تحویل موارد نامشخص پس از بررسی سرویس ایمیل",
        permissions=["change"],
    )
    def confirm_sent(self, request, queryset):
        queryset.filter(status="review").update(status="sent")

    @admin.action(
        description="تأیید عدم تحویل موارد نامشخص و بازگرداندن به صف",
        permissions=["change"],
    )
    def confirm_unsent(self, request, queryset):
        queryset.filter(status="review").update(status="pending", started_at=None)

    def has_add_permission(self, request):
        return False

    @admin.action(description="تلاش مجدد برای ارسال‌های ناموفق", permissions=["change"])
    def retry(self, request, queryset):
        queryset.filter(status="failed").update(status="pending", started_at=None)
