from django.contrib import admin

from .models import Course, CourseLevel


class CourseLevelInline(admin.TabularInline):
    model = CourseLevel
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    inlines = [CourseLevelInline]
    list_display = ("title", "badge", "audience", "level", "price_from", "show_on_home", "order", "is_active")
    list_editable = ("show_on_home", "order", "is_active")
    list_filter = ("audience", "level", "is_active")
    search_fields = ("title", "short_description")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (None, {"fields": ("title", "slug", "hero_title", "badge", "short_description", "intro")}),
        ("Card look", {"fields": ("card_color", "arabic_word", "arabic_letter")}),
        ("Filters", {"fields": ("audience", "level")}),
        ("Course page", {"fields": ("about", "what_you_learn", "who_is_it_for", "syllabus")}),
        ("Quick facts", {"fields": ("price_from", "age_label", "class_length", "days", "teacher_option", "languages", "certificate")}),
        ("SEO", {"fields": ("meta_title", "meta_description"), "classes": ("collapse",)}),
        ("Visibility", {"fields": ("show_on_home", "order", "is_active")}),
    )
