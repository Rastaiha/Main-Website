from django.core.exceptions import ValidationError


def validate_image_size(image):
    if image.size > 5 * 1024 * 1024:
        raise ValidationError("حجم تصویر باید حداکثر ۵ مگابایت باشد.")


def validate_square_image(image):
    if not image.width or not 0.8 <= image.height / image.width <= 1.2:
        raise ValidationError("برای نوشته، تصویری نزدیک به مربع انتخاب کنید.")


def validate_file_size(file):
    if file.size > 50 * 1024 * 1024:
        raise ValidationError("حجم فایل باید حداکثر ۵۰ مگابایت باشد.")
