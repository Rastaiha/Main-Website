from django.contrib.contenttypes.models import ContentType
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404

from .models import Document


def attachments(obj):
    return Document.objects.filter(
        content_type=ContentType.objects.get_for_model(obj), object_id=obj.pk
    )


def download(request, pk=None):
    if pk is None:
        try:
            pk = int(request.GET.get("id", ""))
        except ValueError:
            raise Http404
    doc = get_object_or_404(Document, pk=pk)
    try:
        return FileResponse(doc.file.open("rb"), as_attachment=True)
    except (FileNotFoundError, ValueError):
        raise Http404
