import logging
from time import time
from django.conf import settings
from django.db import DatabaseError, transaction
from django.db.models import F
from django.http import HttpResponse
from django.utils import timezone
from django.utils.crypto import salted_hmac
from .models import DailyCount, FormWindow

log = logging.getLogger(__name__)
PUBLIC = {
    "home",
    "events",
    "event",
    "album",
    "blog",
    "category",
    "post",
    "members",
    "contact",
}
LIMITS = {"contact": 6, "submit": 12, "subscribe": 6, "login": 15}


def limited(request, name):
    address = request.META.get("REMOTE_ADDR", "")
    if getattr(settings, "TRUST_CADDY", False):
        address = request.META.get("HTTP_X_RASTA_CLIENT") or address
    window = int(time()) // 600
    key = salted_hmac("forms", f"{window}:{name}:{address}").hexdigest()
    with transaction.atomic():
        bucket, created = FormWindow.objects.get_or_create(
            key=key, defaults={"window": window}
        )
        if created:
            FormWindow.objects.filter(window__lt=window - 1).delete()
        return not FormWindow.objects.filter(
            pk=bucket.pk, count__lt=LIMITS[name]
        ).update(count=F("count") + 1)


class SiteOperations:
    def __init__(self, get_response):
        self.get_response = get_response

    def process_view(self, request, view, args, kwargs):
        name = request.resolver_match.url_name
        if request.method == "POST" and name in LIMITS and limited(request, name):
            return HttpResponse(
                "تعداد درخواست‌ها زیاد است. چند دقیقهٔ دیگر دوباره تلاش کنید.",
                status=429,
                headers={"Retry-After": str(600 - int(time()) % 600)},
            )

    def __call__(self, request):
        response = self.get_response(request)
        name = getattr(request.resolver_match, "url_name", None)
        if request.method == "GET" and getattr(settings, "COUNT_VIEWS", True):
            if response.status_code >= 500:
                name = "server_error"
            elif (
                response.status_code != 200
                or name not in PUBLIC
                or request.user.is_staff
            ):
                return response
            try:
                keys = {"day": timezone.localdate(), "section": name}
                if not DailyCount.objects.filter(**keys).update(count=F("count") + 1):
                    row, created = DailyCount.objects.get_or_create(**keys)
                    if not created:
                        DailyCount.objects.filter(pk=row.pk).update(
                            count=F("count") + 1
                        )
            except DatabaseError:
                log.exception("Could not record daily count")
        return response
