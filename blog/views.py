from django.core.paginator import Paginator
from django.db.models import F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from .models import Category, Post

PER_PAGE = 9


def post_list(request, slug=None):
    posts = Post.published.select_related("category")
    category = None
    if slug:
        category = get_object_or_404(Category, slug=slug)
        posts = posts.filter(category=category)

    q = request.GET.get("q", "").strip()
    if q:
        posts = posts.filter(Q(title__icontains=q) | Q(subtitle__icontains=q) | Q(content__icontains=q))

    featured = None
    page_num = request.GET.get("page", "1")
    if not q and not category and page_num in ("", "1"):
        featured = posts.filter(is_featured=True).first() or posts.first()
        if featured:
            posts = posts.exclude(pk=featured.pk)

    page = Paginator(posts, PER_PAGE).get_page(page_num)
    return render(request, "blog/list.html", {
        "page_obj": page,
        "posts": page.object_list,
        "featured": featured,
        "categories": Category.objects.all(),
        "active_category": category,
        "q": q,
    })


def post_detail(request, slug):
    post = get_object_or_404(Post.objects.select_related("category"), slug=slug)
    if not post.is_live and not request.user.is_staff:
        raise Http404
    # Count a view once per session per post.
    seen = request.session.setdefault("seen_posts", [])
    if post.pk not in seen and not request.user.is_staff:
        Post.objects.filter(pk=post.pk).update(views=F("views") + 1)
        seen.append(post.pk)
        request.session.modified = True

    related = Post.published.select_related("category").exclude(pk=post.pk)
    if post.category_id:
        same = list(related.filter(category=post.category)[:3])
        if len(same) < 3:
            same += list(related.exclude(pk__in=[p.pk for p in same])[: 3 - len(same)])
        related = same
    else:
        related = list(related[:3])

    return render(request, "blog/detail.html", {"post": post, "related": related})
