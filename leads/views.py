from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from courses.models import Course

from .forms import ContactForm, SubscribeForm, TrialRequestForm
from .models import Subscriber


def _notify(subject, body):
    to = settings.LEADS_NOTIFY_EMAIL
    if not to:
        return
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [to], fail_silently=True)
    except Exception:  # never break the visitor's form because email failed
        pass


def _safe_next(request, fallback):
    nxt = request.POST.get("next") or request.META.get("HTTP_REFERER") or fallback
    if url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        return nxt
    return fallback


def free_trial(request):
    initial = {}
    course_slug = request.GET.get("course")
    if course_slug:
        course = Course.objects.filter(slug=course_slug, is_active=True).first()
        if course:
            initial["course"] = course

    if request.method == "POST":
        form = TrialRequestForm(request.POST)
        if form.is_valid():
            lead = form.save(commit=False)
            lead.source_page = request.session.get("landing_page", "")[:255]
            lead.utm_source = request.session.get("utm_source", "")[:80]
            lead.utm_campaign = request.session.get("utm_campaign", "")[:80]
            lead.save()
            _notify(
                f"New free trial request: {lead.full_name}",
                f"Name: {lead.full_name}\nEmail: {lead.email}\nPhone: {lead.phone}\nCountry: {lead.country}\n"
                f"Course: {lead.course}\nAge: {lead.student_age}\nTeacher: {lead.preferred_teacher}\n"
                f"Time: {lead.preferred_time}\nMessage: {lead.message}",
            )
            return redirect("leads:thanks")
    else:
        form = TrialRequestForm(initial=initial)
    return render(request, "leads/free_trial.html", {"form": form})


def thanks(request):
    return render(request, "leads/thanks.html")


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            msg = form.save()
            _notify(f"New contact message: {msg.subject or msg.name}", f"From: {msg.name} <{msg.email}>\n\n{msg.message}")
            messages.success(request, "Thank you. Your message has been sent and we will reply soon.")
            return redirect("leads:contact")
    else:
        form = ContactForm()
    return render(request, "leads/contact.html", {"form": form})


@require_POST
def subscribe(request):
    form = SubscribeForm(request.POST)
    back = _safe_next(request, reverse("blog:list"))
    if form.is_valid():
        email = form.cleaned_data["email"].lower()
        sub, created = Subscriber.objects.get_or_create(email=email, defaults={"source_page": back[:255]})
        if not created and not sub.is_active:
            sub.is_active = True
            sub.save(update_fields=["is_active"])
        messages.success(request, "You are subscribed. Look out for our next Quran learning tip.")
    else:
        messages.error(request, "Please enter a valid email address.")
    return redirect(f"{back}#subscribe")
