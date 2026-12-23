from tempfile import TemporaryDirectory

import jdatetime
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.core import mail
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.blog.models import BlogPost, Category, Comment, Reply
from apps.contact_us.models import UserFeedback
from apps.doc.models import Document
from apps.events.models import Event, EventPhoto
from apps.intro.models import HomepageData
from apps.newsletter.models import Delivery, EmailText, Subscriber
from apps.shortener.models import Shortener


class WebsiteTests(TestCase):
    def test_empty(self):
        for url in [
            "/",
            "/blog/",
            "/events/",
            "/members/",
            "/contact_us/",
            "/admin_chi/login/",
        ]:
            self.assertEqual(self.client.get(url).status_code, 200)
        for url in [
            "/events/100/",
            "/doc/download/20/",
            "/blog/posts/1/b/",
            "/go/unknown/",
        ]:
            self.assertEqual(self.client.get(url).status_code, 404)

    @override_settings(COUNT_VIEWS=False)
    def test_no_video(self):
        HomepageData.objects.create(intro="رستا")
        with self.assertNumQueries(5):
            self.assertContains(self.client.get("/"), "رستا")

    @override_settings(COUNT_VIEWS=False)
    def test_blog_queries(self):
        category = Category.objects.create(title="علم", url="science")
        for i in range(13):
            BlogPost.objects.create(
                title=f"article {i}", summary="text", text="body"
            ).categories.add(category)
        with self.assertNumQueries(4):
            response = self.client.get("/blog/")
        self.assertEqual(len(response.context["page"]), 9)
        self.assertEqual(
            len(self.client.get("/blog/science/?page=2").context["page"]), 4
        )
        self.assertEqual(
            len(self.client.get("/blog/?q=article%2012").context["page"]), 1
        )

    def test_discussion(self):
        post = BlogPost.objects.create(
            title="test", summary="read", text="<b>hello</b>"
        )
        fields = {
            "author_name": "reader",
            "email": "a@example.org",
            "text": "reader question",
        }
        self.assertEqual(
            self.client.post(
                "/blog/submit_c_r/", dict(fields, post=post.pk)
            ).status_code,
            302,
        )
        entry = Comment.objects.get()
        url = reverse("post", args=[post.pk, "test"])
        self.assertNotContains(self.client.get(url), "reader question")
        entry.show = True
        entry.save()
        self.assertContains(self.client.get(url), "reader question")
        self.client.post("/blog/submit_c_r/", dict(fields, comment=entry.pk))
        self.assertFalse(Reply.objects.get().show)
        self.assertEqual(self.client.post("/blog/submit_c_r/", {}).status_code, 400)

    def test_contact(self):
        self.assertEqual(self.client.post("/contact_us/", {}).status_code, 200)
        self.assertFalse(UserFeedback.objects.exists())
        self.client.post(
            "/contact_us/",
            dict(name="Ali", email="a@example.org", text="hello", type="other"),
        )
        self.assertEqual(UserFeedback.objects.get().text, "hello")

    def test_event(self):
        item = Event.objects.create(
            name="sky",
            poster="old.jpg",
            location="Tehran",
            date=jdatetime.datetime(
                1404, 8, 2, 17, tzinfo=timezone.get_current_timezone()
            ),
            description="Night",
        )
        EventPhoto.objects.create(event=item, photo="sky.jpg")
        item.name = "star"
        item.save()
        self.assertEqual(item.poster.name, "old.jpg")
        self.assertContains(self.client.get(reverse("event", args=[item.pk])), "Night")
        self.assertContains(
            self.client.get(reverse("album", args=[item.pk])), "sky.jpg"
        )

    def test_file(self):
        with TemporaryDirectory() as root, self.settings(MEDIA_ROOT=root):
            doc = Document.objects.create(
                caption="file",
                file=ContentFile(b"hello", name="r.txt"),
                object_id=1,
                content_type=ContentType.objects.get_for_model(Event),
            )
            response = self.client.get(reverse("download", args=[doc.pk]))
            self.assertEqual(b"".join(response.streaming_content), b"hello")
            self.assertTrue(response.closed)

    def test_link(self):
        link = Shortener.objects.create(main_url="https://example.org/")
        self.assertRedirects(
            self.client.get("/go/" + link.shortened_url + "/"),
            link.main_url,
            fetch_redirect_response=False,
        )
        link.refresh_from_db()
        self.assertEqual(link.clicks, 1)

    def test_subscription(self):
        self.assertEqual(self.client.post("/notify", {"email": "bad"}).status_code, 400)
        for _ in range(2):
            self.client.post("/notify", {"email": "a@example.org"})
        user = Subscriber.objects.get()
        url = reverse("unsubscribe", args=[user.unique_id])
        self.client.get(url)
        self.assertFalse(Subscriber.objects.get().unsubscribed)
        self.client.post(url)
        self.assertTrue(Subscriber.objects.get().unsubscribed)
        self.client.post("/notify", {"email": user.email})
        self.assertFalse(Subscriber.objects.get().unsubscribed)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_outbox(self):
        issue = EmailText.objects.create(subject="draft", text="news")
        Subscriber.objects.create(email="a@example.org")
        other = Subscriber.objects.create(email="b@example.org")
        issue.subject = "final"
        issue.save()
        self.assertFalse(Delivery.objects.exists())
        self.assertTrue(issue.enqueue())
        self.assertFalse(issue.enqueue())
        other.unsubscribed = True
        other.save()
        call_command("deliver")
        call_command("deliver")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, "final")
        self.assertEqual(Delivery.objects.filter(status="skipped").count(), 1)

    def test_admin(self):
        user = get_user_model().objects.create_superuser("local", email="a@example.org")
        self.client.force_login(user)
        for name in [
            "events_event",
            "blog_blogpost",
            "newsletter_emailtext",
            "intro_homepagedata",
            "members_rastamember",
        ]:
            self.assertEqual(
                self.client.get(reverse("admin:" + name + "_add")).status_code, 200
            )

    def test_editor_upload(self):
        from io import BytesIO
        from PIL import Image
        from pathlib import Path
        from django.core.files.uploadedfile import SimpleUploadedFile

        user = get_user_model().objects.create_superuser(
            "editor", email="editor@example.org"
        )
        self.client.force_login(user)
        buf = BytesIO()
        Image.new("RGB", (25, 25), "red").save(buf, "PNG")
        with TemporaryDirectory() as root, self.settings(MEDIA_ROOT=root):
            response = self.client.post(
                reverse("editor_upload"),
                {"image": SimpleUploadedFile("test.png", buf.getvalue(), "image/png")},
            )
            self.assertEqual(response.status_code, 200)
            target = Path(root) / response.json()["location"].removeprefix("/media/")
            with Image.open(target) as img:
                self.assertEqual(img.format, "WEBP")

    def test_missing_image_and_partial_date(self):
        item = Event.objects.create(
            name="no poster",
            location="Tehran",
            month_only=True,
            date=jdatetime.datetime(
                1404, 8, 1, 12, tzinfo=timezone.get_current_timezone()
            ),
            description="event",
        )
        result = self.client.get(reverse("event", args=[item.pk]))
        self.assertContains(result, "/static/missing.png")
        self.assertContains(result, "آبان ۱۴۰۴")
        self.assertNotContains(result, "ساعت")
        post = BlogPost.objects.create(title="no cover", summary="summary", text="body")
        self.assertContains(self.client.get("/blog/"), "/static/missing.png")
        self.assertContains(
            self.client.get(reverse("post", args=[post.pk, "no-cover"])),
            "/static/missing.png",
        )


class ManagementTests(TestCase):
    def test_dashboard(self):
        url = reverse("admin:index")
        self.assertEqual(self.client.get(url).status_code, 302)
        user = get_user_model().objects.create_user("viewer")
        self.client.force_login(user)
        self.assertEqual(self.client.get(url).status_code, 302)
        user.is_staff = True
        user.save()
        page = self.client.get(url)
        self.assertEqual(page.charset.lower(), "utf-8")
        self.assertContains(page, "مدیریت رستا")
        self.assertNotContains(page, "theme.js")
        self.assertNotContains(page, "dark_mode.css")
        self.assertNotContains(page, "theme-toggle")
        self.assertNotContains(page, reverse("admin:auth_user_changelist"))
        self.assertNotContains(page, reverse("admin:events_event_add"))

    def test_contact_limit(self):
        for _ in range(6):
            self.assertEqual(self.client.post("/contact_us/").status_code, 200)
        self.assertEqual(self.client.post("/contact_us/").status_code, 429)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_explicit_reply(self):
        msg = UserFeedback.objects.create(
            name="Ali", email="a@example.org", text="hello", type="other"
        )
        self.client.force_login(get_user_model().objects.create_superuser("local"))
        url = reverse("admin:contact_us_userfeedback_change", args=[msg.pk])
        self.client.post(url, {"answer": "پاسخ"})
        msg.refresh_from_db()
        self.assertEqual(msg.answer, "پاسخ")
        self.assertFalse(mail.outbox)
        for _ in range(2):
            self.client.post(url, {"answer": "پاسخ", "_reply": "1"})
        msg.refresh_from_db()
        self.assertTrue(msg.answered_at)
        self.assertEqual(len(mail.outbox), 1)

    def test_schedule(self):
        from datetime import timedelta

        Subscriber.objects.create(email="a@example.org")
        issue = EmailText.objects.create(
            subject="news",
            text="text",
            scheduled_for=timezone.now() + timedelta(days=1),
        )
        self.assertTrue(issue.enqueue())
        call_command("deliver")
        self.assertEqual(Delivery.objects.get().status, "pending")
        Delivery.objects.update(
            status="sending", started_at=timezone.now() - timedelta(hours=1)
        )
        call_command("deliver")
        self.assertEqual(Delivery.objects.get().status, "review")
        self.assertFalse(mail.outbox)

    def test_kamva(self):
        from django.core.exceptions import ValidationError
        from apps.events.models import validate_kamva

        with self.assertRaises(ValidationError):
            validate_kamva("https://kamva.academy.example.org/")
        item = Event.objects.create(
            name="sky",
            location="Tehran",
            description="Night",
            date=jdatetime.datetime(
                1404, 8, 2, 17, tzinfo=timezone.get_current_timezone()
            ),
        )
        path = reverse("event", args=[item.pk])
        self.assertNotContains(self.client.get(path), "kamva.academy")
        item.kamva_url = "https://kamva.academy/example"
        item.save()
        self.assertContains(self.client.get(path), item.kamva_url)


class EditorRegressionTests(TestCase):
    def setUp(self):
        self.client.force_login(get_user_model().objects.create_superuser("editor"))

    def test_edit_archived_comment(self):
        post = BlogPost.objects.create(title="خبر", text="متن", summary="خلاصه")
        comment = Comment.objects.create(
            post=post, email="", author_name="مینا", text="پیام"
        )
        payload = dict(author_name="مینا", text="ویرایش", post=post.pk)
        page = self.client.post(
            reverse("admin:blog_comment_change", args=[comment.pk]), payload
        )
        self.assertEqual(page.status_code, 302)
        comment.refresh_from_db()
        self.assertFalse(comment.show)
        self.assertEqual(comment.text, "ویرایش")
        self.assertEqual(comment.email, "")
        self.assertEqual(
            self.client.post("/blog/submit_c_r/", payload).status_code, 400
        )

    def test_event_persian_date(self):
        from django.contrib import admin
        from django.test import RequestFactory

        request = RequestFactory().get("/")
        request.user = get_user_model()(is_staff=True, is_superuser=True)
        EventForm = admin.site.get_model_admin(Event).get_form(request)

        form = EventForm(
            data=dict(
                name="گردهمایی",
                location="تهران",
                description="متن",
                date_0="۱۴۰۴/۰۵/۱۲",
                date_1="۱۷:۳۰",
            )
        )
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(
            Event.objects.get(pk=form.save().pk).date.strftime("%Y-%m-%d %H:%M"),
            "1404-05-12 17:30",
        )

    def test_invalid_category(self):
        for url in ["a/b", "submit_c_r"]:
            self.client.post(
                reverse("admin:blog_category_add"), dict(title="دسته", url=url)
            )
            self.assertFalse(Category.objects.filter(url=url).exists())

    def test_admin_unsubscribe(self):
        user = Subscriber.objects.create(email="someone@example.org")
        issue = EmailText.objects.create(subject="خبر", text="متن")
        self.assertTrue(issue.enqueue())
        path = reverse("admin:newsletter_subscriber_change", args=[user.pk])
        self.assertEqual(
            self.client.post(
                path, dict(email=user.email, unsubscribed="on")
            ).status_code,
            302,
        )
        user.refresh_from_db()
        self.assertIsNotNone(user.date_unsubscribed)
        self.assertEqual(Delivery.objects.get().status, "skipped")
        old = user.unique_id
        self.client.post(path, dict(email=user.email))
        user.refresh_from_db()
        self.assertNotEqual(user.unique_id, old)
        self.assertIsNone(user.date_unsubscribed)
