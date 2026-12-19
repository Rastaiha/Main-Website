from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from apps.doc.views import attachments

from .models import Event


def listing(request):
    events = Event.objects.order_by("-date", "-pk")
    q = request.GET.get("q", "").strip()[:100]
    if q:
        events = events.filter(name__icontains=q)
    return render(
        request,
        "list.html",
        {
            "title": "رویدادها",
            "q": q,
            "page": Paginator(events, 9).get_page(request.GET.get("page")),
        },
    )


def detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    return render(
        request,
        "detail.html",
        {
            "title": event.name,
            "event": event,
            "docs": attachments(event),
            "album": event.eventphoto_set.exists(),
        },
    )


def album(request, pk):
    event = get_object_or_404(Event, pk=pk)
    return render(
        request,
        "album.html",
        {
            "title": "تصاویر " + event.name,
            "event": event,
            "page": Paginator(event.eventphoto_set.order_by("pk"), 18).get_page(
                request.GET.get("page")
            ),
        },
    )
