"""Persian permission labels while retaining Django's account forms and checks."""

from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin, UserAdmin
from django.contrib.auth.models import Group, User


def permission_label(permission):
    model = permission.content_type.model_class()
    if model is None:
        return str(permission)
    meta = model._meta
    actions = {"view": "مشاهده", "add": "افزودن", "change": "ویرایش", "delete": "حذف"}
    action = next(
        (
            label
            for key, label in actions.items()
            if permission.codename == f"{key}_{meta.model_name}"
        ),
        None,
    )
    if not action:
        return str(permission)
    section = {"auth": "دسترسی‌ها", "admin": "مدیریت"}.get(
        meta.app_label, meta.app_config.verbose_name
    )
    title = {
        "admin.logentry": "سابقهٔ تغییرات",
        "auth.permission": "مجوز",
        "auth.user": "کاربر",
    }.get(meta.label_lower, meta.verbose_name)
    return f"{section} | {action} {title}"


class PermissionLabels:
    def formfield_for_manytomany(self, db_field, request, **kwargs):
        field = super().formfield_for_manytomany(db_field, request, **kwargs)
        if field and db_field.name in {"permissions", "user_permissions"}:
            field.label_from_instance = permission_label
            field.queryset = field.queryset.select_related("content_type")
        return field


admin.site.unregister([User, Group])


@admin.register(User)
class AccountAdmin(PermissionLabels, UserAdmin):
    pass


@admin.register(Group)
class AccessGroupAdmin(PermissionLabels, GroupAdmin):
    pass
