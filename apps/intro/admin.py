from django.db.models import Subquery, Case, When, Value
from django.contrib import admin

from .models import HomepageData, UpcomingEvent


@admin.register(HomepageData)
class HomePageAdmin(admin.ModelAdmin):
    fields = ["intro", "video_url"]
    ordering = ["-pk"]
    list_display = ["__str__", "active"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)

        return qs.annotate(
            current=Case(
                When(
                    pk=Subquery(qs.order_by("-pk").values("pk")[:1]), then=Value(True)
                ),
                default=Value(False),
            )
        )

    @admin.display(boolean=True, description="در حال نمایش")
    def active(self, obj):
        return obj.current


@admin.register(UpcomingEvent)
class UpcomingEventAdmin(admin.ModelAdmin):
    fields = [
        "poster",
        "intro",
        "title",
        "button_link",
        "button_name",
        "show_on_homepage",
    ]
