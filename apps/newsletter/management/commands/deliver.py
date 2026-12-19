import logging
from datetime import timedelta
from smtplib import SMTPException, SMTPServerDisconnected
from time import sleep

from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.db import close_old_connections
from django.db.models import Q
from django.urls import reverse
from django.utils import timezone
from apps.newsletter.models import Delivery

logger = logging.getLogger(__name__)


def deliver(batch):
    now = timezone.now()
    # Do not automatically resend messages that SMTP may already have accepted.
    Delivery.objects.filter(status="sending").filter(
        Q(started_at__isnull=True) | Q(started_at__lt=now - timedelta(minutes=15))
    ).update(status="review")
    pending = Delivery.objects.filter(status="pending").filter(
        Q(issue__scheduled_for__isnull=True) | Q(issue__scheduled_for__lte=now)
    )
    for pk in list(pending.order_by("pk").values_list("pk", flat=True)[:batch]):
        claimed = timezone.now()
        if not pending.filter(pk=pk).update(status="sending", started_at=claimed):
            continue
        row = (
            Delivery.objects.select_related("recipient", "issue").filter(pk=pk).first()
        )
        if not row:
            continue
        sub, issue = row.recipient, row.issue
        state = "skipped"
        if not sub.unsubscribed:
            url = settings.SITE_URL + reverse("unsubscribe", args=[sub.unique_id])
            text = issue.text
            if issue.link:
                text += f"\n{issue.link_text or ''} {issue.link}"
            try:
                sent = send_mail(
                    issue.subject, text + "\n\nلغو عضویت\n" + url, None, [sub.email]
                )
                state = "sent" if sent else "failed"
            except (TimeoutError, ConnectionError, SMTPServerDisconnected):
                state = "review"
            except (OSError, SMTPException, ValueError):
                state = "failed"
        Delivery.objects.filter(pk=pk, status="sending", started_at=claimed).update(
            status=state
        )


class Command(BaseCommand):
    help = "Process up to 100 queued emails, or poll continuously."

    def add_arguments(self, parser):
        parser.add_argument("--loop", action="store_true")

    def handle(self, *args, **options):
        while True:
            if options["loop"]:
                close_old_connections()
            try:
                deliver(100)
            except Exception:
                if not options["loop"]:
                    raise
                logger.exception("Newsletter batch interrupted")
            if not options["loop"]:
                return
            sleep(10)
