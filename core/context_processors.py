from courses.models import Course

from .models import SiteSettings


def site_context(request):
    return {
        "site": SiteSettings.load(),
        "footer_courses": Course.objects.filter(is_active=True).only("title", "slug")[:6],
    }
