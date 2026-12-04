from django import forms

from courses.models import Course

from .models import ContactMessage, Subscriber, TrialRequest

COUNTRIES = [
    "United States", "United Kingdom", "Canada", "Australia", "United Arab Emirates", "Pakistan",
    "Saudi Arabia", "Qatar", "Kuwait", "Bahrain", "Oman", "Ireland", "New Zealand", "Germany",
    "France", "Netherlands", "Belgium", "Sweden", "Norway", "Denmark", "South Africa", "Malaysia",
    "Singapore", "India", "Bangladesh", "Other",
]


class HoneypotMixin(forms.Form):
    """Hidden field that real people never fill. Bots usually do."""

    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Spam detected.")
        return ""


class TrialRequestForm(HoneypotMixin, forms.ModelForm):
    country = forms.ChoiceField(choices=[("", "Select country")] + [(c, c) for c in COUNTRIES])
    course = forms.ModelChoiceField(queryset=Course.objects.filter(is_active=True), empty_label="Select a course")
    school_going = forms.TypedChoiceField(
        choices=[("", "-"), ("1", "Yes"), ("0", "No")],
        coerce=lambda v: v == "1",
        required=False,
        empty_value=None,
        widget=forms.RadioSelect,
    )

    class Meta:
        model = TrialRequest
        fields = [
            "full_name", "email", "phone", "country", "course", "student_age",
            "preferred_teacher", "preferred_time", "message", "school_going",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "e.g. Aisha Khan"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "+1 555 000 0000"}),
            "student_age": forms.NumberInput(attrs={"placeholder": "e.g. 9", "min": 3, "max": 99}),
            "preferred_time": forms.TextInput(attrs={"placeholder": "e.g. Weekdays after 5pm"}),
            "message": forms.Textarea(attrs={"placeholder": "Anything we should know?", "rows": 4}),
        }
        labels = {"preferred_teacher": "Preferred teacher"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["school_going"].choices = [("1", "Yes"), ("0", "No")]
        self.fields["preferred_teacher"].choices = [("", "Male / Female"), ("female", "Female"), ("male", "Male")]


class ContactForm(HoneypotMixin, forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "subject": forms.TextInput(attrs={"placeholder": "How can we help?"}),
            "message": forms.Textarea(attrs={"placeholder": "Write your message", "rows": 5}),
        }


class SubscribeForm(HoneypotMixin, forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"placeholder": "Your email address"}))
