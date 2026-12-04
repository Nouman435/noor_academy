import csv

from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html

from .models import ContactMessage, LeadStatus, Subscriber, TrialRequest


def export_csv(modeladmin, request, queryset):
    meta = modeladmin.model._meta
    fields = [f for f in meta.fields]
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{meta.model_name}s.csv"'
    writer = csv.writer(response)
    writer.writerow([f.verbose_name for f in fields])
    for obj in queryset:
        writer.writerow([getattr(obj, f.name) for f in fields])
    return response


export_csv.short_description = "Export selected to CSV"


def _status_action(status):
    def action(modeladmin, request, queryset):
        queryset.update(status=status)

    action.__name__ = f"mark_{status}"
    action.short_description = f"Mark as: {LeadStatus(status).label}"
    return action


STATUS_ACTIONS = [_status_action(s) for s in LeadStatus.values]


def _whatsapp_link(number):
    digits = "".join(c for c in number if c.isdigit())
    if not digits:
        return "-"
    return format_html('<a href="https://wa.me/{}" target="_blank">WhatsApp</a>', digits)


@admin.register(TrialRequest)
class TrialRequestAdmin(admin.ModelAdmin):
    list_display = ("full_name", "course", "country", "phone", "whatsapp", "status", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "course", "country", "preferred_teacher", "created_at")
    search_fields = ("full_name", "email", "phone", "country")
    readonly_fields = ("created_at", "source_page", "utm_source", "utm_campaign")
    actions = [export_csv, *STATUS_ACTIONS]
    date_hierarchy = "created_at"

    @admin.display(description="Chat")
    def whatsapp(self, obj):
        return _whatsapp_link(obj.phone)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "status", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "created_at")
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("created_at",)
    actions = [export_csv, *STATUS_ACTIONS]


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "is_active", "source_page", "created_at")
    list_filter = ("is_active",)
    search_fields = ("email",)
    actions = [export_csv]
