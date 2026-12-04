from django.db import models
from django.urls import reverse


class Course(models.Model):
    AUDIENCE_CHOICES = [
        ("kids", "Kids"),
        ("adults", "Adults"),
        ("all", "Kids and adults"),
    ]
    LEVEL_CHOICES = [
        ("beginner", "Beginners"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]
    COLOR_CHOICES = [("emerald", "Emerald"), ("sand", "Sand"), ("gold", "Gold")]

    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    hero_title = models.CharField(max_length=160, blank=True, help_text="Big heading on the course page. Defaults to the title.")
    badge = models.CharField(max_length=60, help_text="Short label, e.g. 'Ages 4+ · Beginners'")
    arabic_word = models.CharField(max_length=20, blank=True, help_text="Arabic word shown on the card, e.g. حفظ")
    arabic_letter = models.CharField(max_length=4, blank=True, help_text="Single letter used on the home page card, e.g. ح")
    card_color = models.CharField(max_length=10, choices=COLOR_CHOICES, default="emerald")
    audience = models.CharField(max_length=10, choices=AUDIENCE_CHOICES, default="all")
    level = models.CharField(max_length=15, choices=LEVEL_CHOICES, default="beginner")
    short_description = models.CharField(max_length=220)
    intro = models.TextField(blank=True, help_text="Paragraph under the course page heading.")
    about = models.TextField(blank=True)
    what_you_learn = models.TextField(blank=True, help_text="One item per line.")
    who_is_it_for = models.TextField(blank=True)
    price_from = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    age_label = models.CharField(max_length=40, blank=True, help_text="e.g. Ages 6+")
    class_length = models.CharField(max_length=40, default="30 / 60 min")
    days = models.CharField(max_length=40, default="2 to 5 per week")
    teacher_option = models.CharField(max_length=40, default="Male or female")
    languages = models.CharField(max_length=80, default="English · Urdu · Arabic")
    certificate = models.CharField(max_length=60, default="On completion")
    syllabus = models.FileField(upload_to="syllabus/", blank=True)
    meta_title = models.CharField(max_length=70, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    show_on_home = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("courses:detail", args=[self.slug])

    @property
    def learn_list(self):
        return [x.strip() for x in self.what_you_learn.splitlines() if x.strip()]

    @property
    def filter_tags(self):
        tags = []
        if self.audience in ("kids", "all"):
            tags.append("kids")
        if self.audience in ("adults", "all"):
            tags.append("adults")
        tags.append("beginners" if self.level == "beginner" else "advanced")
        return " ".join(tags)


class CourseLevel(models.Model):
    course = models.ForeignKey(Course, related_name="levels", on_delete=models.CASCADE)
    title = models.CharField(max_length=60, default="Level 1")
    description = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.course} - {self.title}"
