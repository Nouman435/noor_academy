from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from django_summernote.admin import SummernoteModelAdmin

from .models import Category, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "arabic_word", "color", "post_count", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Posts")
    def post_count(self, obj):
        return obj.posts.count()


@admin.register(Post)
class PostAdmin(SummernoteModelAdmin):
    summernote_fields = ("content",)
    list_display = ("title", "category", "status_badge", "is_featured", "published_at", "views", "view_link")
    list_filter = ("status", "category", "is_featured", "published_at")
    search_fields = ("title", "subtitle", "content", "focus_keyword")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_at"
    list_per_page = 25
    actions = ["make_published", "make_draft", "make_featured"]
    readonly_fields = ("views", "created_at", "updated_at")
    fieldsets = (
        (None, {"fields": ("title", "slug", "subtitle", "category", "cover_image", "content")}),
        ("Publishing", {"fields": ("status", "published_at", "is_featured", "author_name", "show_ads")}),
        ("Call to action box", {"fields": ("cta_title", "cta_text"), "classes": ("collapse",)}),
        ("SEO", {"fields": ("meta_title", "meta_description", "focus_keyword")}),
        ("Stats", {"fields": ("views", "created_at", "updated_at"), "classes": ("collapse",)}),
    )

    def save_model(self, request, obj, form, change):
        if not obj.author_id:
            obj.author = request.user
        super().save_model(request, obj, form, change)

    @admin.display(description="Status")
    def status_badge(self, obj):
        if obj.status == Post.DRAFT:
            return format_html('<span style="color:#5E6B66">Draft</span>')
        if obj.published_at > timezone.now():
            return format_html('<span style="color:#B8893B;font-weight:600">Scheduled</span>')
        return format_html('<span style="color:#0E4D3F;font-weight:600">Live</span>')

    @admin.display(description="")
    def view_link(self, obj):
        return format_html('<a href="{}" target="_blank">View</a>', obj.get_absolute_url())

    @admin.action(description="Publish selected posts")
    def make_published(self, request, queryset):
        queryset.update(status=Post.PUBLISHED)

    @admin.action(description="Move selected posts to draft")
    def make_draft(self, request, queryset):
        queryset.update(status=Post.DRAFT)

    @admin.action(description="Make the first selected post the featured post")
    def make_featured(self, request, queryset):
        first = queryset.first()
        if first:
            Post.objects.update(is_featured=False)
            Post.objects.filter(pk=first.pk).update(is_featured=True)
