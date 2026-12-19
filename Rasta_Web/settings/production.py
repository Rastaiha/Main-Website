import os

from .base import *
from .base import env

DEBUG = False
SECRET_KEY = os.environ["RASTA_WEB_SECRET_KEY"]
ALLOWED_HOSTS = os.environ["RASTA_WEB_ALLOWED_HOSTS"].split(",")
SITE_URL = os.environ["RASTA_WEB_SITE_URL"].rstrip("/")
CSRF_TRUSTED_ORIGINS = [SITE_URL]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": env("RASTA_WEB_DB_HOST", "db"),
        "PORT": env("RASTA_WEB_DB_PORT", "5432"),
        "NAME": os.environ["RASTA_WEB_DB_NAME"],
        "USER": os.environ["RASTA_WEB_DB_USER"],
        "PASSWORD": os.environ["RASTA_WEB_DB_PASS"],
    }
}
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_HSTS_SECONDS = 3600
TRUST_CADDY = env("TRUST_CADDY", "0") == "1"
