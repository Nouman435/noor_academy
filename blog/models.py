import math
import re

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags
from django.utils.text import slugify


class Category(models.Model):
    COLOR_CHOICES = [("emerald", "Emerald"), ("sand", "Sand"), ("gold", "Gold")]

    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    arabic_word = models.CharField(max_length=20, blank=True, help_text="Shown on post cards, e.g. تجويد")
    color = models.CharField(max_length=10, choices=COLOR_CHOICES, default="emerald")
    description = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("blog:category", args=[self.slug])


class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Post.PUBLISHED, published_at__lte=timezone.now())


class Post(models.Model):
    DRAFT, PUBLISHED = "draft", "published"
    STATUS_CHOICES = [(DRAFT, "Draft"), (PUBLISHED, "Published")]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    subtitle = models.CharField(max_length=260, blank=True, help_text="One-line summary under the title. Also used on cards.")
    category = models.ForeignKey(Category, related_name="posts", on_delete=models.SET_NULL, null=True, blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    author_name = models.CharField(max_length=80, default="Academy team", help_text="Name shown on the post.")
    cover_image = models.ImageField(upload_to="blog/%Y/%m/", blank=True, help_text="Optional. Without an image the card shows the category's Arabic word on a pattern.")
    content = models.TextField(help_text="Use 'Header 2' for section titles. They become the contents list.")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=DRAFT)
    published_at = models.DateTimeField(default=timezone.now, help_text="Set a future date to schedule the post.")
    is_featured = models.BooleanField(default=False, help_text="Featured post appears in the big card at the top of the blog.")
    show_ads = models.BooleanField(default=True, help_text="Show AdSense units on this post.")
    cta_title = models.CharField(max_length=120, blank=True, default="Want a teacher to guide you?")
    cta_text = models.CharField(max_length=200, blank=True, default="Our classes are one-on-one, for kids and adults. The first class is free.")
    meta_title = models.CharField(max_length=70, blank=True, help_text="SEO title. Defaults to the post title.")
    meta_description = models.CharField(max_length=160, blank=True, help_text="SEO description. Defaults to the subtitle.")
    focus_keyword = models.CharField(max_length=80, blank=True)
    views = models.PositiveIntegerField(default=0, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = models.Manager()
    published = PublishedManager()

    class Meta:
        ordering = ["-published_at"]
        indexes = [models.Index(fields=["status", "published_at"])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200] or "post"
            slug, n = base, 2
            while Post.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("blog:detail", args=[self.slug])

    @property
    def read_time(self):
        words = len(strip_tags(self.content).split())
        return max(1, math.ceil(words / 200))

    @property
    def excerpt(self):
        if self.subtitle:
            return self.subtitle
        text = re.sub(r"\s+", " ", strip_tags(self.content)).strip()
        return (text[:157] + "...") if len(text) > 160 else text

    @property
    def seo_title(self):
        return self.meta_title or self.title

    @property
    def seo_description(self):
        return self.meta_description or self.excerpt

    @property
    def is_live(self):
        return self.status == self.PUBLISHED and self.published_at <= timezone.now()
