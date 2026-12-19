from django.shortcuts import render

from apps.blog.models import BlogPost
from apps.events.models import Event, EventPhoto

from .models import HomepageData, UpcomingEvent


def index(request):
    return render(
        request,
        "home.html",
        {
            "gallery": EventPhoto.objects.filter(home_order__isnull=False)
            .exclude(photo="")
            .select_related("event")
            .order_by("home_order", "pk")[:6],
            "intro": HomepageData.objects.last(),
            "feature": UpcomingEvent.objects.filter(show_on_homepage=True).last(),
            "events": Event.objects.order_by("-date", "-pk")[:3],
            "posts": BlogPost.objects.prefetch_related("categories").order_by(
                "-publish_date", "-pk"
            )[:3],
        },
    )
