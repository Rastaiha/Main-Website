from django.contrib import admin

from apps.doc.admin import DocumentInline

from .models import Event, EventPhoto


class PhotoInline(admin.TabularInline):
    model = EventPhoto
    extra = 1


@admin.register(EventPhoto)
class EventPhotoAdmin(admin.ModelAdmin):
    list_display = ["event", "thumbnail", "home_order"]
    list_editable = ["home_order"]
    list_filter = ["event"]
    list_select_related = ["event"]

    @admin.display(description="عکس")
    def thumbnail(self, obj):
        from django.utils.html import format_html

        return (
            format_html(
                '<img src="{}" loading="lazy" height="72" alt="">', obj.photo.url
            )
            if obj.photo
            else "—"
        )


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ["name", "when", "location", "kamva"]
    ordering = ["-date"]
    fieldsets = [
        ("اطلاعات رویداد", {"fields": ["name", "location", "date", "month_only"]}),
        ("معرفی رویداد", {"fields": ["poster", "summary", "description"]}),
        ("لینک‌های اختیاری", {"fields": ["kamva_url", "teaser_link"]}),
    ]

    @admin.display(description="تاریخ برگزاری", ordering="date")
    def when(self, obj):
        from apps.intro.presentation import event_date

        return event_date(obj)

    @admin.display(description="دکمهٔ کاموا")
    def kamva(self, obj):
        return "فعال" if obj.kamva_url else "پنهان"

    search_fields = ["name", "location"]
    inlines = [PhotoInline, DocumentInline]
