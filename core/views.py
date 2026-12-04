from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.decorators.cache import cache_page

from blog.models import Post
from courses.models import Course

from .models import FAQ, LegalPage, PricingPlan, SiteSettings, Teacher, Testimonial


def home(request):
    return render(request, "core/home.html", {
        "courses": Course.objects.filter(is_active=True, show_on_home=True)[:6],
        "course_total": Course.objects.filter(is_active=True).count(),
        "teachers": Teacher.objects.filter(is_active=True)[:4],
        "testimonials": Testimonial.objects.filter(is_active=True)[:3],
        "posts": Post.published.select_related("category")[:3],
    })


def about(request):
    return render(request, "core/about.html", {
        "course_total": Course.objects.filter(is_active=True).count(),
        "teachers": Teacher.objects.filter(is_active=True)[:4],
    })


def pricing(request):
    plans = PricingPlan.objects.filter(is_active=True)
    return render(request, "core/pricing.html", {
        "plans_30": plans.filter(class_length=30),
        "plans_60": plans.filter(class_length=60),
        "faqs": FAQ.objects.filter(is_active=True),
    })


def legal(request, slug):
    page = get_object_or_404(LegalPage, slug=slug)
    return render(request, "core/legal.html", {"page": page, "legal_pages": LegalPage.objects.all()})


def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /summernote/",
        "Disallow: /free-trial/thank-you/",
        "",
        f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


def ads_txt(request):
    site = SiteSettings.load()
    pub = site.adsense_publisher_id.replace("ca-", "") if site.adsense_publisher_id else ""
    body = f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n" if pub else "# Add your AdSense publisher ID in the admin under Site settings.\n"
    return HttpResponse(body, content_type="text/plain")


def page_not_found(request, exception):
    return render(request, "404.html", status=404)
