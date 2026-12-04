from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from blog.models import Category, Post
from courses.models import Course

from .models import LegalPage


class StaticSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return ["core:home", "core:about", "courses:list", "core:pricing", "blog:list", "leads:free_trial", "leads:contact"]

    def location(self, item):
        return reverse(item)


class PostSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.9

    def items(self):
        return Post.published.all()

    def lastmod(self, obj):
        return obj.updated_at


class CategorySitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.5

    def items(self):
        return Category.objects.all()


class CourseSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return Course.objects.filter(is_active=True)


class LegalSitemap(Sitemap):
    changefreq = "yearly"
    priority = 0.2

    def items(self):
        return LegalPage.objects.all()


sitemaps = {
    "static": StaticSitemap,
    "posts": PostSitemap,
    "categories": CategorySitemap,
    "courses": CourseSitemap,
    "legal": LegalSitemap,
}
