from django.db import models


class LeadStatus(models.TextChoices):
    NEW = "new", "New"
    CONTACTED = "contacted", "Contacted"
    TRIAL_BOOKED = "trial_booked", "Trial booked"
    ENROLLED = "enrolled", "Enrolled"
    NOT_INTERESTED = "lost", "Not interested"


class TrialRequest(models.Model):
    TEACHER_CHOICES = [("", "No preference"), ("female", "Female"), ("male", "Male")]

    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField("Phone / WhatsApp", max_length=40)
    country = models.CharField(max_length=60)
    course = models.ForeignKey("courses.Course", on_delete=models.SET_NULL, null=True)
    student_age = models.PositiveSmallIntegerField(null=True, blank=True)
    preferred_teacher = models.CharField(max_length=10, choices=TEACHER_CHOICES, blank=True)
    preferred_time = models.CharField(max_length=120, blank=True)
    school_going = models.BooleanField(null=True, blank=True)
    message = models.TextField(blank=True)

    status = models.CharField(max_length=20, choices=LeadStatus.choices, default=LeadStatus.NEW)
    admin_notes = models.TextField(blank=True)
    source_page = models.CharField(max_length=255, blank=True, help_text="Page the visitor came from.")
    utm_source = models.CharField(max_length=80, blank=True)
    utm_campaign = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Free trial request"

    def __str__(self):
        return f"{self.full_name} - {self.course or 'No course'}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=160, blank=True)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=LeadStatus.choices, default=LeadStatus.NEW)
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name}: {self.subject or self.message[:40]}"


class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    source_page = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Newsletter subscriber"

    def __str__(self):
        return self.email
