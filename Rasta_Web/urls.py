from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from apps.blog import views as blog
from apps.contact_us.views import contact
from apps.doc.views import download
from apps.doc.editor import upload
from apps.events import views as events
from apps.intro import views as home
from apps.members.views import members
from apps.newsletter import views as mail
from apps.shortener.views import go

from . import admin_access  # noqa: F401

admin.site.site_header = "مدیریت رستا"
admin.site.site_title = "رستا"
admin.site.index_template = "admin/overview.html"
urlpatterns = [
    path("", home.index, name="home"),
    path("events/", events.listing, name="events"),
    path("events/<int:pk>/", events.detail, name="event"),
    path("events/<int:pk>/album/", events.album, name="album"),
    path("blog/", blog.listing, name="blog"),
    path("blog/submit_c_r/", blog.submit, name="submit"),
    path("blog/posts/<int:pk>/<str:rest>/", blog.detail, name="post"),
    path("blog/<str:category>/", blog.listing, name="category"),
    path("members/", members, name="members"),
    path("contact_us/", contact, name="contact"),
    path("doc/download/<int:pk>/", download, name="download"),
    path("download/", download),
    path("go/<str:code>/", go, name="go"),
    path("notify", mail.subscribe, name="subscribe"),
    path("newsletter/unsubscribe/<uuid:uid>/", mail.unsubscribe, name="unsubscribe"),
    path("admin_chi/insert-image/", upload, name="editor_upload"),
    path("admin_chi/", admin.site.urls),
    path("tinymce/", include("tinymce.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
