import uuid

from django import forms
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from django.db import transaction
from .models import Subscriber, Delivery


@require_POST
def subscribe(request):
    try:
        email = forms.EmailField(max_length=254).clean(request.POST.get("email"))
    except forms.ValidationError:
        if request.POST.get("web"):
            messages.error(request, "ایمیل را به شکل name@example.com بنویسید.")
            return redirect("home")
        return JsonResponse({"success": False}, status=400)
    sub, _ = Subscriber.objects.get_or_create(email=email)
    if sub.unsubscribed:
        sub.unsubscribed = False
        sub.date_unsubscribed = None
        sub.unique_id = uuid.uuid4()
        sub.save()
    if request.POST.get("web"):
        messages.success(request, "عضویت شما در خبرنامه ثبت شد.")
        return redirect("home")
    return JsonResponse({"success": True})


@transaction.atomic
def unsubscribe(request, uid):
    sub = get_object_or_404(Subscriber, unique_id=uid)
    if request.method == "POST" and not sub.unsubscribed:
        sub.unsubscribed = True
        Delivery.objects.filter(recipient=sub, status__in=["pending", "failed"]).update(
            status="skipped"
        )
        sub.date_unsubscribed = timezone.now()
        sub.save()
    return render(
        request,
        "unsubscribe.html",
        {"title": "لغو عضویت در خبرنامه", "done": sub.unsubscribed},
    )
