import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
env = os.getenv
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
INSTALLED_APPS = [
    "django.contrib." + name
    for name in ("admin", "auth", "contenttypes", "sessions", "messages", "staticfiles")
]
INSTALLED_APPS += ["django_jalali", "tinymce"] + [
    "apps." + name
    for name in "intro events blog contact_us doc newsletter shortener members".split()
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "apps.intro.operations.SiteOperations",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "Rasta_Web.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "pages"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
            "builtins": ["apps.intro.presentation"],
        },
    }
]
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation." + n + "Validator"}
    for n in [
        "UserAttributeSimilarity",
        "MinimumLength",
        "CommonPassword",
        "NumericPassword",
    ]
]
LANGUAGE_CODE = "fa"
TIME_ZONE = "Asia/Tehran"
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "assets"]
MEDIA_ROOT = BASE_DIR / "media"
MEDIA_URL = "/media/"
TINYMCE_DEFAULT_CONFIG = {
    "directionality": "rtl",
    "relative_urls": False,
    "remove_script_host": True,
    "promotion": False,
    "menubar": False,
    "toolbar": "undo redo | blocks | bold italic | bullist numlist | link image | alignright aligncenter alignleft | code",
    "content_style": "body {font: 16px/2 Tahoma,sans-serif;} img {max-width:100%;height:auto}",
    "height": 400,
    "plugins": "link image lists code",
    "license_key": "gpl",
}
EMAIL_HOST = env("EMAIL_HOST", "localhost")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_USE_TLS = env("EMAIL_TLS", "1") == "1"
EMAIL_HOST_USER = env("EMAIL_USERNAME", "")
EMAIL_HOST_PASSWORD = env("EMAIL_PASSWORD", "")
EMAIL_TIMEOUT = 15
DEFAULT_FROM_EMAIL = env("FROM_EMAIL", "rasta@localhost")
SITE_URL = env("RASTA_WEB_SITE_URL", "http://127.0.0.1:8765").rstrip("/")
