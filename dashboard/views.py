import csv
from pathlib import PurePosixPath

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import SetPasswordForm
from django.contrib.auth.views import LoginView
from django.contrib.auth.models import Group
from django.contrib.sites.models import Site
from django.core.exceptions import FieldDoesNotExist, PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404, HttpResponse, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django_summernote.models import Attachment

from blog.models import Category, Post
from core.models import FAQ, LegalPage, PricingPlan, SiteSettings, Teacher, Testimonial
from courses.models import Course, CourseLevel
from leads.models import ContactMessage, LeadStatus, Subscriber, TrialRequest

from .forms import StaffAuthenticationForm, model_form_for

User = get_user_model()


SECTION_SPECS = {
    "posts": {
        "label": "Blog posts",
        "singular": "blog post",
        "model": Post,
        "list_fields": ("title", "category", "status", "published_at", "cover_image"),
        "search_fields": ("title", "subtitle", "content"),
        "filters": ("status", "category", "is_featured"),
        "ordering": "-updated_at",
        "bulk_actions": (
            ("publish", "Publish selected posts"),
            ("draft", "Move selected posts to drafts"),
            ("feature", "Make first selected post featured"),
        ),
    },
    "categories": {
        "label": "Blog categories",
        "singular": "category",
        "model": Category,
        "list_fields": ("name", "arabic_word", "color", "order"),
        "search_fields": ("name", "description"),
        "filters": ("color",),
        "ordering": "order",
    },
    "courses": {
        "label": "Courses",
        "singular": "course",
        "model": Course,
        "list_fields": ("title", "audience", "level", "is_active"),
        "search_fields": ("title", "short_description"),
        "filters": ("audience", "level", "is_active"),
        "ordering": "order",
    },
    "course-levels": {
        "label": "Course levels",
        "singular": "course level",
        "model": CourseLevel,
        "list_fields": ("course", "title", "description", "order"),
        "search_fields": ("title", "description"),
        "ordering": "order",
    },
    "site-settings": {
        "label": "Site settings",
        "singular": "site settings",
        "model": SiteSettings,
        "list_fields": ("site_name", "tagline", "email", "phone"),
        "search_fields": ("site_name", "email"),
        "ordering": "pk",
        "singleton": True,
        "can_delete": False,
    },
    "teachers": {
        "label": "Teachers",
        "singular": "teacher",
        "model": Teacher,
        "list_fields": ("name", "title", "country", "is_active"),
        "search_fields": ("name", "title", "country"),
        "filters": ("gender", "is_active"),
        "ordering": "order",
    },
    "testimonials": {
        "label": "Testimonials",
        "singular": "testimonial",
        "model": Testimonial,
        "list_fields": ("name", "course", "country", "rating", "is_active"),
        "search_fields": ("name", "course", "quote"),
        "filters": ("is_active",),
        "ordering": "order",
    },
    "faqs": {
        "label": "FAQs",
        "singular": "FAQ",
        "model": FAQ,
        "list_fields": ("question", "order", "is_active"),
        "search_fields": ("question", "answer"),
        "filters": ("is_active",),
        "ordering": "order",
    },
    "pricing-plans": {
        "label": "Pricing plans",
        "singular": "pricing plan",
        "model": PricingPlan,
        "list_fields": ("name", "class_length", "price", "is_popular", "is_active"),
        "search_fields": ("name", "features"),
        "filters": ("class_length", "is_active"),
        "ordering": "order",
    },
    "legal-pages": {
        "label": "Legal pages",
        "singular": "legal page",
        "model": LegalPage,
        "list_fields": ("title", "slug", "updated"),
        "search_fields": ("title", "intro", "body"),
        "ordering": "title",
    },
    "trial-requests": {
        "label": "Trial requests",
        "singular": "trial request",
        "model": TrialRequest,
        "list_fields": ("full_name", "course", "country", "phone", "status", "created_at"),
        "search_fields": ("full_name", "email", "phone", "country"),
        "filters": ("status", "course"),
        "ordering": "-created_at",
        "export_csv": True,
        "bulk_status": True,
    },
    "contact-messages": {
        "label": "Contact messages",
        "singular": "contact message",
        "model": ContactMessage,
        "list_fields": ("name", "email", "subject", "status", "created_at"),
        "search_fields": ("name", "email", "subject", "message"),
        "filters": ("status",),
        "ordering": "-created_at",
        "export_csv": True,
        "bulk_status": True,
    },
    "subscribers": {
        "label": "Newsletter subscribers",
        "singular": "subscriber",
        "model": Subscriber,
        "list_fields": ("email", "is_active", "source_page", "created_at"),
        "search_fields": ("email", "source_page"),
        "filters": ("is_active",),
        "ordering": "-created_at",
        "export_csv": True,
    },
    "site-domains": {
        "label": "Site domains",
        "singular": "site domain",
        "model": Site,
        "list_fields": ("domain", "name"),
        "search_fields": ("domain", "name"),
        "ordering": "domain",
    },
    "users": {
        "label": "Users",
        "singular": "user",
        "model": User,
        "list_fields": ("username", "email", "is_staff", "is_superuser", "is_active", "last_login"),
        "search_fields": ("username", "email", "first_name", "last_name"),
        "filters": ("is_staff", "is_superuser", "is_active"),
        "ordering": "username",
        "superuser_only": True,
    },
    "groups": {
        "label": "Groups",
        "singular": "group",
        "model": Group,
        "list_fields": ("name",),
        "search_fields": ("name",),
        "ordering": "name",
        "superuser_only": True,
    },
    "editor-uploads": {
        "label": "Editor uploads",
        "singular": "editor upload",
        "model": Attachment,
        "list_fields": ("name", "file", "uploaded"),
        "search_fields": ("name",),
        "ordering": "-uploaded",
    },
}


class StaffLoginView(LoginView):
    template_name = "dashboard/login.html"
    authentication_form = StaffAuthenticationForm
    redirect_authenticated_user = False

    def get_success_url(self):
        return reverse("dashboard:home")


def _section(section, user):
    try:
        spec = SECTION_SPECS[section]
    except KeyError as exc:
        raise Http404("Management section not found.") from exc
    if spec.get("superuser_only") and not user.is_superuser:
        raise PermissionDenied
    return spec


def _navigation(user):
    return [
        {
            "key": key,
            "label": spec["label"],
            "count": spec["model"].objects.count(),
        }
        for key, spec in SECTION_SPECS.items()
        if not spec.get("superuser_only") or user.is_superuser
    ]


def _context(user, section=None, **extra):
    context = {
        "sections": _navigation(user),
        "active_section": section,
        "section": section,
    }
    context.update(extra)
    return context


@staff_member_required(login_url="dashboard:login")
def dashboard_home(request):
    totals = {
        "published_posts": Post.published.count(),
        "draft_posts": Post.objects.filter(status=Post.DRAFT).count(),
        "courses": Course.objects.filter(is_active=True).count(),
        "new_trials": TrialRequest.objects.filter(status=LeadStatus.NEW).count(),
        "new_messages": ContactMessage.objects.filter(status=LeadStatus.NEW).count(),
    }
    return render(request, "dashboard/home.html", _context(request.user, totals=totals))


def _field_cell(obj, field_name):
    try:
        field = obj._meta.get_field(field_name)
    except FieldDoesNotExist:
        return {"label": field_name, "value": str(getattr(obj, field_name))}

    value = getattr(obj, field_name)
    display = getattr(obj, f"get_{field_name}_display", None)
    if callable(display):
        value = display()

    image_url = ""
    if field.get_internal_type() == "ImageField":
        image_url = value.url if value else ""
        value = PurePosixPath(value.name).name if value else "No image"
    elif field.get_internal_type() == "FileField":
        value = PurePosixPath(value.name).name if value else "No file"
    elif value is None:
        value = "—"

    return {"label": field.verbose_name, "value": str(value), "image_url": image_url}


def _status_options(spec):
    try:
        return spec["model"]._meta.get_field("status").choices
    except FieldDoesNotExist:
        return ()


def _filter_choices(spec, field_name):
    field = spec["model"]._meta.get_field(field_name)
    if field.choices:
        return field.choices
    if field.get_internal_type() == "BooleanField":
        return ((True, "Yes"), (False, "No"))
    if field.is_relation:
        return tuple((obj.pk, str(obj)) for obj in field.related_model.objects.all())
    return ()


def _filtered_queryset(request, spec):
    queryset = spec["model"].objects.all()
    query = request.GET.get("q", "").strip()
    if query:
        conditions = Q()
        for field in spec["search_fields"]:
            conditions |= Q(**{f"{field}__icontains": query})
        queryset = queryset.filter(conditions)

    active_filters = []
    for field_name in spec.get("filters", ()):
        choices = _filter_choices(spec, field_name)
        selected = request.GET.get(f"f_{field_name}", "").strip()
        valid_values = {str(value) for value, _ in choices}
        if selected in valid_values:
            queryset = queryset.filter(**{field_name: selected})
        elif selected:
            messages.error(request, f"The {field_name.replace('_', ' ')} filter is not valid.")
            selected = ""
        active_filters.append(
            {
                "name": field_name,
                "label": spec["model"]._meta.get_field(field_name).verbose_name.title(),
                "choices": [
                    {
                        "value": str(value),
                        "label": label,
                        "selected": str(value) == selected,
                    }
                    for value, label in choices
                ],
            }
        )

    return queryset, query, active_filters, _status_options(spec)


@staff_member_required(login_url="dashboard:login")
def section_list(request, section):
    spec = _section(section, request.user)
    if spec.get("singleton"):
        obj = spec["model"].load()
        return redirect("dashboard:edit", section=section, pk=obj.pk)

    if request.method == "POST":
        status_options = _status_options(spec)
        if not spec.get("bulk_status") and not spec.get("bulk_actions"):
            return HttpResponseNotAllowed(["GET"])
        selected_ids = request.POST.getlist("selected")
        if not selected_ids:
            messages.error(request, "Select at least one record to update.")
        elif spec.get("bulk_status"):
            status = request.POST.get("bulk_status", "")
            valid_statuses = {str(value) for value, _ in status_options}
            if status not in valid_statuses:
                messages.error(request, "Choose a valid status for the selected records.")
            else:
                updated_count = spec["model"].objects.filter(pk__in=selected_ids).update(status=status)
                messages.success(request, f"Updated {updated_count} record(s).")
        else:
            action = request.POST.get("bulk_action", "")
            valid_actions = dict(spec["bulk_actions"])
            if action not in valid_actions:
                messages.error(request, "Choose a valid action for the selected records.")
            elif action == "publish":
                updated_count = spec["model"].objects.filter(pk__in=selected_ids).update(status=Post.PUBLISHED)
                messages.success(request, f"Published {updated_count} post(s).")
            elif action == "draft":
                updated_count = spec["model"].objects.filter(pk__in=selected_ids).update(status=Post.DRAFT)
                messages.success(request, f"Moved {updated_count} post(s) to drafts.")
            elif action == "feature":
                first_selected = spec["model"].objects.filter(pk__in=selected_ids).first()
                if first_selected:
                    Post.objects.update(is_featured=False)
                    Post.objects.filter(pk=first_selected.pk).update(is_featured=True)
                    messages.success(request, f"Featured: {first_selected.title}.")
        return redirect("dashboard:section", section=section)
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])

    queryset, query, active_filters, status_options = _filtered_queryset(request, spec)
    queryset = queryset.order_by(spec["ordering"])
    page_obj = Paginator(queryset, 20).get_page(request.GET.get("page"))
    rows = [
        (obj, [_field_cell(obj, field) for field in spec["list_fields"]])
        for obj in page_obj.object_list
    ]
    columns = [
        spec["model"]._meta.get_field(field).verbose_name.title()
        for field in spec["list_fields"]
    ]
    return render(
        request,
        "dashboard/list.html",
        _context(
            request.user,
            section,
            spec=spec,
            page_obj=page_obj,
            rows=rows,
            columns=columns,
            query=query,
            active_filters=active_filters,
            status_options=status_options,
            bulk_actions=spec.get("bulk_actions", ()),
        ),
    )


@staff_member_required(login_url="dashboard:login")
def section_export(request, section):
    spec = _section(section, request.user)
    if not spec.get("export_csv"):
        raise Http404("Export is not available for this section.")
    queryset, _, _, _ = _filtered_queryset(request, spec)
    queryset = queryset.order_by(spec["ordering"])

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{section}.csv"'
    writer = csv.writer(response)
    fields = list(spec["model"]._meta.fields)
    writer.writerow([field.verbose_name for field in fields])
    for obj in queryset:
        writer.writerow([_csv_value(getattr(obj, field.name)) for field in fields])
    return response


def _csv_value(value):
    value = "" if value is None else str(value)
    if value.lstrip(" \t\r\n").startswith(("=", "+", "-", "@")):
        return f"'{value}"
    return value


@staff_member_required(login_url="dashboard:login")
def object_create(request, section):
    spec = _section(section, request.user)
    if spec.get("singleton"):
        obj = spec["model"].load()
        return redirect("dashboard:edit", section=section, pk=obj.pk)
    return _object_form(request, section, spec)


@staff_member_required(login_url="dashboard:login")
def object_edit(request, section, pk):
    spec = _section(section, request.user)
    if spec.get("singleton"):
        instance = spec["model"].load()
    else:
        instance = get_object_or_404(spec["model"], pk=pk)
    return _object_form(request, section, spec, instance)


def _object_form(request, section, spec, instance=None):
    form_class = model_form_for(spec["model"], instance=instance)
    if request.method == "POST":
        form = form_class(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            obj = form.save(commit=False)
            if isinstance(obj, Post) and not obj.author_id:
                obj.author = request.user
            obj.save()
            form.save_m2m()
            messages.success(request, f"{spec['singular'].capitalize()} saved.")
            return redirect("dashboard:section", section=section)
    else:
        form = form_class(instance=instance)

    return render(
        request,
        "dashboard/form.html",
        _context(
            request.user,
            section,
            spec=spec,
            form=form,
            instance=instance,
            is_create=instance is None,
            can_change_password=isinstance(instance, User) and request.user.is_superuser,
        ),
    )


@staff_member_required(login_url="dashboard:login")
def object_delete(request, section, pk):
    spec = _section(section, request.user)
    if not spec.get("can_delete", True):
        raise Http404("This item cannot be deleted.")
    obj = get_object_or_404(spec["model"], pk=pk)
    if obj == request.user:
        raise PermissionDenied("You cannot delete the account you are currently using.")
    if request.method == "POST":
        obj.delete()
        messages.success(request, f"{spec['singular'].capitalize()} deleted.")
        return redirect("dashboard:section", section=section)
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET", "POST"])
    return render(
        request,
        "dashboard/delete.html",
        _context(request.user, section, spec=spec, object=obj),
    )


@staff_member_required(login_url="dashboard:login")
def user_password(request, pk):
    _section("users", request.user)
    user = get_object_or_404(User, pk=pk)
    form = SetPasswordForm(user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Password updated for {user.get_username()}.")
        return redirect("dashboard:edit", section="users", pk=user.pk)
    if request.method not in ("GET", "POST"):
        return HttpResponseNotAllowed(["GET", "POST"])
    return render(
        request,
        "dashboard/user_password.html",
        _context(request.user, "users", user=user, form=form),
    )


@login_required(login_url="dashboard:login")
@require_POST
def staff_logout(request):
    if not request.user.is_staff:
        raise Http404
    logout(request)
    return redirect("dashboard:login")
