from django.contrib.syndication.views import Feed
from django.urls import reverse_lazy

from core.models import SiteSettings

from .models import Post


class LatestPostsFeed(Feed):
    link = reverse_lazy("blog:list")

    def title(self):
        return f"{SiteSettings.load().site_name} blog"

    def description(self):
        return SiteSettings.load().meta_description

    def items(self):
        return Post.published.all()[:20]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.excerpt

    def item_pubdate(self, item):
        return item.published_at
