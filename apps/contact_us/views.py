from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ContactUsForm


def contact(request):
    form = ContactUsForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        form.save()
        messages.success(request, "پیامتان به دست تیم رستا رسید.")
        return redirect("contact")
    return render(request, "contact.html", {"form": form, "title": "تماس با ما"})
