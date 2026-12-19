import nh3
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def fa(value):
    return str(value).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))


@register.filter
def solar(value):
    months = (
        "فروردین اردیبهشت خرداد تیر مرداد شهریور مهر آبان آذر دی بهمن اسفند".split()
    )
    return fa(f"{value.day} {months[value.month - 1]} {value.year}")


@register.filter
def rich(value):
    return mark_safe(nh3.clean(value or "", url_schemes={"http", "https", "mailto"}))


@register.filter
def slugify_fa(value):
    from django.utils.text import slugify

    return slugify(value, allow_unicode=True) or "post"


@register.filter
def clock(value):
    return fa(value.strftime("%H:%M"))


@register.filter
def event_date(event):
    full_date = solar(event.date)
    return full_date.split(" ", 1)[1] if event.month_only else full_date


@register.simple_tag
def overview(user):
    from .dashboard import overview as build_dashboard

    return build_dashboard(user)


@register.simple_tag
def panel_groups(apps):
    links = {
        m["object_name"]: (m["name"], m["admin_url"] or m["add_url"])
        for app in apps
        for m in app["models"]
        if m["admin_url"] or m["add_url"]
    }
    names = {
        "HomepageData": "معرفی رستا",
        "EventPhoto": "عکس‌های رویداد",
        "UserFeedback": "صندوق پیام‌ها",
        "User": "حساب‌های کاربری",
        "Group": "گروه‌های دسترسی",
        "Delivery": "وضعیت ارسال",
        "Shortener": "لینک‌های کوتاه",
    }
    for label, items in [
        (
            "محتوای سایت",
            "Event BlogPost EventPhoto Category HomepageData UpcomingEvent RastaMember Term Shortener",
        ),
        ("ارتباط با مخاطبان", "UserFeedback Comment Reply"),
        ("خبرنامه", "EmailText Subscriber Delivery"),
        ("دسترسی‌ها", "User Group"),
        ("سایر بخش‌ها", " ".join(links)),
    ]:
        rows = []
        for key in items.split():
            if key in links:
                name, url = links.pop(key)
                rows.append((names.get(key, name), url))
        if rows:
            yield label, rows


@register.simple_tag
def pelak_available():
    from django.conf import settings

    return all(
        (settings.BASE_DIR / "assets" / f"PelakFA-{weight}.ttf").is_file()
        for weight in ("Regular", "SemiBold", "Bold", "ExtraBold", "Black")
    )
