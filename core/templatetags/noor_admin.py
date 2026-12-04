from datetime import timedelta

from django import template
from django.db.models import Sum
from django.utils import timezone

from blog.models import Post
from leads.models import ContactMessage, Subscriber, TrialRequest

register = template.Library()


@register.simple_tag
def admin_stats():
    since = timezone.now() - timedelta(days=30)
    return {
        "live_posts": Post.published.count(),
        "drafts": Post.objects.filter(status=Post.DRAFT).count(),
        "views": Post.objects.aggregate(v=Sum("views"))["v"] or 0,
        "new_trials": TrialRequest.objects.filter(status="new").count(),
        "trials_30": TrialRequest.objects.filter(created_at__gte=since).count(),
        "new_messages": ContactMessage.objects.filter(status="new").count(),
        "subscribers": Subscriber.objects.filter(is_active=True).count(),
    }
