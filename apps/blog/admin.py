from django import forms
from django.contrib import admin

from apps.doc.admin import DocumentInline

from .models import BlogPost, Category, Comment, Reply


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = "__all__"

    def clean_url(self):
        value = self.cleaned_data["url"]
        if value in {".", "..", "submit_c_r"} or any(c in value for c in "/?#\\"):
            raise forms.ValidationError(
                "برای دسته‌بندی یک نام کوتاه بدون نشانی کامل یا اسلش وارد کنید."
            )
        return value


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    form = CategoryForm
    list_display = ["title", "url"]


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

    def get_readonly_fields(self, request, obj=None):
        # The public archive has no private addresses for historical comments.
        return ("email",) if obj and not obj.email else ()
