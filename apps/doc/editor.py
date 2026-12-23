from io import BytesIO
from uuid import uuid4

from django import forms
from django.contrib.admin.views.decorators import staff_member_required
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST
from PIL import Image, ImageOps

from Rasta_Web.utils import validate_image_size


class Upload(forms.Form):
    image = forms.ImageField(validators=[validate_image_size])


@staff_member_required
@require_POST
def upload(request):
    if not any(
        request.user.has_perm(f"{app}.{action}_{model}")
        for app, model in [
            ("events", "event"),
            ("blog", "blogpost"),
            ("intro", "homepagedata"),
            ("intro", "upcomingevent"),
        ]
        for action in ("add", "change")
    ):
        return HttpResponseForbidden()
    form = Upload(request.POST, request.FILES)
    if not form.is_valid():
        return JsonResponse({"error": "یک تصویر تا ۵ مگابایت انتخاب کنید."}, status=400)
    try:
        with Image.open(form.cleaned_data["image"]) as image:
            if image.width * image.height > 24000000:
                raise ValueError
            image.thumbnail((1920, 1920))
            output = BytesIO()
            ImageOps.exif_transpose(image).save(output, "WEBP", quality=88)
    except (OSError, ValueError):
        return JsonResponse(
            {"error": "تصویر خوانا نیست یا بیش از ۲۴ مگاپیکسل است."}, status=400
        )
    name = default_storage.save(
        f"articles/{uuid4().hex}.webp", ContentFile(output.getvalue())
    )
    return JsonResponse({"location": default_storage.url(name)})
