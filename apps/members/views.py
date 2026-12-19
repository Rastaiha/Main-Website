from django.shortcuts import render

from .models import Term


def members(request):
    return render(
        request,
        "members.html",
        {
            "title": "اعضای رستا",
            "terms": Term.objects.prefetch_related("members").order_by("-end", "-pk"),
        },
    )
