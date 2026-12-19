from django.contrib.contenttypes.admin import GenericTabularInline

from .models import Document


class DocumentInline(GenericTabularInline):
    model = Document
    extra = 1
