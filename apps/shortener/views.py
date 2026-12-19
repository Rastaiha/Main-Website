from django.db.models import F
from django.shortcuts import get_object_or_404, redirect

from .models import Shortener


def go(request, code):
    link = get_object_or_404(Shortener, shortened_url=code)
    Shortener.objects.filter(pk=link.pk).update(clicks=F("clicks") + 1)
    return redirect(link.main_url)
