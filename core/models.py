from django.db import models
from django.urls import reverse


class SiteSettings(models.Model):
    """One row that holds every site-wide setting editable from the admin."""

    site_name = models.CharField(max_length=120, default="Dr. Farhat Hashmi")
    tagline = models.CharField(max_length=120, default="Online Quran Academy")
    meta_description = models.CharField(
        max_length=300,
        default="One-on-one Quran, Tajweed and Hifz classes for kids and adults with certified male and female teachers.",
    )
    logo = models.ImageField(upload_to="site/", blank=True, help_text="Optional. Leave empty to use the built-in star logo.")
    favicon = models.ImageField(upload_to="site/", blank=True)
    default_share_image = models.ImageField(upload_to="site/", blank=True, help_text="Used for social sharing when a page has no image.")

    phone = models.CharField(max_length=40, default="+92 302 5118704")
    whatsapp_number = models.CharField(max_length=30, default="923025118704", help_text="Digits only, with country code. Used for wa.me links.")
    email = models.EmailField(default="info@drfarhathashmi.com")
    address = models.CharField(max_length=255, default="7 AK Brohi Rd, H-11/4, Islamabad, Pakistan")
    top_bar_text = models.CharField(max_length=160, default="Classes in USA, UK, Canada, Australia and more")
    footer_about = models.TextField(
        default="Quran and Tajweed classes for kids and adults, taught one-on-one by certified teachers. Operating in the USA · UAE · Pakistan."
    )
    google_maps_embed_url = models.URLField(blank=True, max_length=600, help_text="The src URL from Google Maps > Share > Embed a map.")

    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    x_url = models.URLField(blank=True)

    # Monetisation and analytics
    adsense_enabled = models.BooleanField(default=False, help_text="Switch on once Google AdSense approves the site.")
    adsense_publisher_id = models.CharField(max_length=40, blank=True, help_text="Looks like ca-pub-1234567890123456")
    adsense_auto_ads = models.BooleanField(default=True, help_text="Let Google place ads automatically in addition to the slots below.")
    ad_slot_in_article = models.CharField(max_length=20, blank=True, help_text="Ad unit slot ID shown inside blog posts.")
    ad_slot_sidebar = models.CharField(max_length=20, blank=True, help_text="Ad unit slot ID shown in the blog post sidebar.")
    ad_slot_blog_list = models.CharField(max_length=20, blank=True, help_text="Ad unit slot ID shown on the blog listing page.")
    ad_insert_after_paragraph = models.PositiveSmallIntegerField(default=3, help_text="In-article ad goes after this paragraph.")
    google_analytics_id = models.CharField(max_length=30, blank=True, help_text="GA4 measurement ID, e.g. G-XXXXXXX")
    google_site_verification = models.CharField(max_length=100, blank=True, help_text="Content of the Search Console meta tag.")
    extra_head_html = models.TextField(blank=True, help_text="Advanced: extra tags placed inside <head> (pixels, verification tags).")

    class Meta:
        verbose_name = "Site settings"
        verbose_name_plural = "Site settings"

    def __str__(self):
        return "Site settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def ads_ready(self):
        return self.adsense_enabled and self.adsense_publisher_id.startswith("ca-pub-")


class Teacher(models.Model):
    name = models.CharField(max_length=100)
    title = models.CharField(max_length=120, help_text="e.g. Tajweed & Hifz")
    country = models.CharField(max_length=60, blank=True)
    gender = models.CharField(max_length=1, choices=[("F", "Female"), ("M", "Male")], default="F")
    photo = models.ImageField(upload_to="teachers/", blank=True, help_text="Leave empty to show an illustrated placeholder.")
    bio = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    name = models.CharField(max_length=100)
    course = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=60, blank=True)
    quote = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "-id"]

    def __str__(self):
        return f"{self.name} ({self.course})"


class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class PricingPlan(models.Model):
    LENGTH_CHOICES = [(30, "30 min classes"), (60, "60 min classes")]
    name = models.CharField(max_length=60)
    class_length = models.PositiveSmallIntegerField(choices=LENGTH_CHOICES, default=30)
    price = models.DecimalField(max_digits=7, decimal_places=2)
    currency_symbol = models.CharField(max_length=5, default="$")
    days_per_week = models.PositiveSmallIntegerField(default=2)
    classes_per_month = models.PositiveSmallIntegerField(default=8)
    features = models.TextField(blank=True, help_text="One feature per line.")
    is_popular = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["class_length", "order", "price"]

    def __str__(self):
        return f"{self.name} ({self.class_length} min)"

    @property
    def feature_list(self):
        return [f.strip() for f in self.features.splitlines() if f.strip()]

    @property
    def price_display(self):
        return f"{self.price:.0f}" if self.price == int(self.price) else f"{self.price}"


class LegalPage(models.Model):
    """Privacy policy, terms, refund policy and so on. Each heading becomes a contents link."""

    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    intro = models.TextField(blank=True)
    body = models.TextField(help_text="Use <h2> headings so they appear in the contents list.")
    updated = models.DateField(auto_now=True)

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:legal", args=[self.slug])
