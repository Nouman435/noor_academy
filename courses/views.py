from django.shortcuts import get_object_or_404, render

from .models import Course


def course_list(request):
    return render(request, "courses/list.html", {"courses": Course.objects.filter(is_active=True)})


def course_detail(request, slug):
    course = get_object_or_404(Course.objects.prefetch_related("levels"), slug=slug, is_active=True)
    related = Course.objects.filter(is_active=True).exclude(pk=course.pk)[:3]
    return render(request, "courses/detail.html", {"course": course, "related": related})
