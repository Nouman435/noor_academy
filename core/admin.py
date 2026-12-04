from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse
from django_summernote.admin import SummernoteModelAdmin

from .models import FAQ, LegalPage, PricingPlan, SiteSettings, Teacher, Testimonial

admin.site.site_header = "Noor Academy Admin"
admin.site.site_title = "Noor Academy Admin"
admin.site.index_title = "Dashboard"


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Brand", {"fields": ("site_name", "tagline", "meta_description", "logo", "favicon", "default_share_image")}),
        ("Contact details", {"fields": ("phone", "whatsapp_number", "email", "address", "top_bar_text", "footer_about", "google_maps_embed_url")}),
        ("Social links", {"fields": ("facebook_url", "instagram_url", "youtube_url", "linkedin_url", "x_url"), "classes": ("collapse",)}),
        ("Google AdSense", {
            "description": "Paste your publisher ID and ad slot IDs from AdSense. ads.txt is generated automatically at /ads.txt.",
            "fields": ("adsense_enabled", "adsense_publisher_id", "adsense_auto_ads", "ad_slot_in_article", "ad_slot_sidebar", "ad_slot_blog_list", "ad_insert_after_paragraph"),
        }),
        ("Analytics and SEO", {"fields": ("google_analytics_id", "google_site_verification", "extra_head_html")}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = SiteSettings.load()
        return redirect(reverse("admin:core_sitesettings_change", args=[obj.pk]))


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("name", "title", "country", "gender", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("gender", "is_active")


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "course", "country", "rating", "order", "is_active")
    list_editable = ("order", "is_active")


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "order", "is_active")
    list_editable = ("order", "is_active")


@admin.register(PricingPlan)
class PricingPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "class_length", "price", "days_per_week", "classes_per_month", "is_popular", "order", "is_active")
    list_editable = ("price", "is_popular", "order", "is_active")
    list_filter = ("class_length",)


@admin.register(LegalPage)
class LegalPageAdmin(SummernoteModelAdmin):
    summernote_fields = ("body",)
    list_display = ("title", "slug", "updated")
    prepopulated_fields = {"slug": ("title",)}
