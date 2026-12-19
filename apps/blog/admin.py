from django.contrib import admin

from apps.doc.admin import DocumentInline

from .models import BlogPost, Category, Comment, Reply

admin.site.register(Category)


@admin.register(BlogPost)
class BlogAdmin(admin.ModelAdmin):
    fields = ["title", "categories", "photo", "summary", "text"]
    list_display = ["title", "publication"]
    ordering = ["-publish_date"]

    @admin.display(description="تاریخ انتشار", ordering="publish_date")
    def publication(self, obj):
        from apps.intro.presentation import solar

        return solar(obj.publish_date)

    search_fields = ["title", "summary"]
    list_filter = ["categories"]
    inlines = [DocumentInline]


@admin.action(description="انتشار دیدگاه‌های انتخابی", permissions=["change"])
def publish(modeladmin, request, queryset):
    queryset.update(show=True)


@admin.register(Reply, Comment)
class DiscussionAdmin(admin.ModelAdmin):
    list_display = ["author_name", "text", "show", "date_time"]
    list_filter = ["show"]
    search_fields = ["author_name", "text"]
    actions = [publish]
