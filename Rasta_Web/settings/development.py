from .base import *
from .base import BASE_DIR, env

DEBUG = True
SECRET_KEY = "local-development-only"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR
        / env(
            "RASTA_LOCAL_DB",
            "public-preview.sqlite3"
            if (BASE_DIR / "public-preview.sqlite3").exists()
            else "local.sqlite3",
        ),
    }
}
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
