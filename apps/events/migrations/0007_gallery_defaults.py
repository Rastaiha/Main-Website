from django.db import migrations

PHOTOS = [
    "06_photo_58128-04-2025_10-23-03.jpg",
    "photo_4_2026-08-01_14-39-21.jpg",
    "02_photo_59422-08-2025_23-18-29.jpg",
    "01_photo_51625-07-2024_21-01-47.jpg",
    "photo_12_2026-08-01_14-43-42.jpg",
]


def defaults(apps, schema_editor):
    photos = apps.get_model("events", "EventPhoto").objects.using(schema_editor.connection.alias)
    if photos.filter(home_order__isnull=False).exists():
        return
    for order, filename in enumerate(PHOTOS, 1):
        photos.filter(photo__endswith="event_photos/" + filename).update(home_order=order)


class Migration(migrations.Migration):
    dependencies = [("events", "0006_eventphoto_home_order")]
    operations = [migrations.RunPython(defaults, migrations.RunPython.noop)]
