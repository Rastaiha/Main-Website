from datetime import timedelta
import jdatetime
from django.db.models import Sum
from django.urls import reverse
from django.utils import timezone
from apps.blog.models import Comment, Reply
from apps.contact_us.models import UserFeedback
from apps.newsletter.models import Delivery
from .models import DailyCount


def overview(user):
    today = timezone.localdate()
    result = {"today": jdatetime.date.fromgregorian(date=today), "tasks": []}

    def add(model, label, params, **filters):
        key = model._meta
        if any(
            user.has_perm(f"{key.app_label}.{op}_{key.model_name}")
            for op in ["view", "change"]
        ):
            url = reverse(f"admin:{key.app_label}_{key.model_name}_changelist")
            result["tasks"].append(
                (label, model.objects.filter(**filters).count(), url + "?" + params)
            )

    add(UserFeedback, "پیام‌های رسیدگی‌نشده", "handled__exact=0", handled=False)
    add(Comment, "دیدگاه‌های منتظر تأیید", "show__exact=0", show=False)
    add(Reply, "پاسخ‌های منتظر تأیید", "show__exact=0", show=False)
    add(Delivery, "ایمیل‌های ناموفق", "status__exact=failed", status="failed")
    add(Delivery, "ایمیل‌های نیازمند بررسی", "status__exact=review", status="review")
    if user.is_superuser:
        days = [today - timedelta(days=i) for i in reversed(range(7))]
        qs = DailyCount.objects.filter(day__range=(days[0], today))
        totals = dict(
            qs.exclude(section="server_error")
            .values_list("day")
            .annotate(total=Sum("count"))
        )
        high = max(totals.values(), default=1)
        result["series"] = [
            (
                jdatetime.date.fromgregorian(date=day).strftime("%m/%d"),
                totals.get(day, 0),
                round(100 * totals.get(day, 0) / high),
            )
            for day in days
        ]
        result["views"] = sum(totals.values())
        result["errors"] = (
            qs.filter(section="server_error").aggregate(n=Sum("count"))["n"] or 0
        )
    from .presentation import solar, event_date
    from apps.events.models import Event
    from apps.blog.models import BlogPost

    result["collections"] = []
    for model, heading, field in [
        (Event, "رویدادها", "date"),
        (BlogPost, "نوشته‌ها", "publish_date"),
    ]:
        key = model._meta
        if any(
            user.has_perm(f"{key.app_label}.{op}_{key.model_name}")
            for op in ("view", "change")
        ):
            prefix = f"admin:{key.app_label}_{key.model_name}_"
            items = model.objects.order_by("-" + field, "-pk")
            rows = [
                (
                    obj.name if model is Event else obj.title,
                    event_date(obj) if model is Event else solar(obj.publish_date),
                    reverse(prefix + "change", args=[obj.pk]),
                )
                for obj in items[:4]
            ]
            result["collections"].append(
                (heading, items.count(), reverse(prefix + "changelist"), rows)
            )
    return result
