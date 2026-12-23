from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from apps.doc.views import attachments

from .forms import CommentForm, ReplyForm
from .models import BlogPost, Category, Comment, Reply


def listing(request, category=None):
    posts = BlogPost.objects.prefetch_related("categories").order_by(
        "-publish_date", "-pk"
    )
    if category:
        posts = posts.filter(categories=get_object_or_404(Category, url=category))
    q = request.GET.get("q", "").strip()[:100]
    if q:
        posts = posts.filter(Q(title__icontains=q) | Q(summary__icontains=q))
    return render(
        request,
        "list.html",
        {
            "title": "وبلاگ",
            "blog": True,
            "q": q,
            "category": category,
            "categories": Category.objects.annotate(total=Count("blog_posts")).order_by(
                "-total", "title"
            ),
            "page": Paginator(posts, 9).get_page(request.GET.get("page")),
        },
    )


def detail(request, pk, rest):
    post = get_object_or_404(BlogPost, pk=pk)
    comments = (
        post.comment_set.filter(show=True)
        .order_by("-pk")
        .prefetch_related(
            Prefetch(
                "reply_set",
                queryset=Reply.objects.filter(show=True).order_by("pk"),
                to_attr="answers",
            )
        )
    )
    return render(
        request,
        "detail.html",
        {
            "title": post.title,
            "post": post,
            "docs": attachments(post),
            "page": Paginator(comments, 20).get_page(request.GET.get("page")),
        },
    )


@require_POST
def submit(request):
    replying = bool(request.POST.get("comment"))
    form = (ReplyForm if replying else CommentForm)(request.POST)
    if replying:
        form.fields["comment"].queryset = Comment.objects.filter(show=True)
    if not form.is_valid():
        return render(
            request,
            "invalid.html",
            {"title": "دیدگاه ثبت نشد", "form": form},
            status=400,
        )
    obj = form.save(commit=False)
    obj.show = False
    obj.save()
    post = obj.comment.post if replying else obj.post
    messages.success(request, "دیدگاه شما پس از تأیید منتشر می‌شود.")
    return redirect("post", post.pk, slugify(post.title, allow_unicode=True) or "post")
