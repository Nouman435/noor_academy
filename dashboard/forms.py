from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserChangeForm, UserCreationForm
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.forms import modelform_factory
from django_summernote.widgets import SummernoteWidget

from blog.models import Post
from core.models import LegalPage

User = get_user_model()


class StaffAuthenticationForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise ValidationError("This account is not permitted to access the management panel.")


class DashboardUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "is_staff",
            "is_superuser",
            "groups",
            "user_permissions",
        )


class DashboardUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "is_staff",
            "is_superuser",
            "groups",
            "user_permissions",
        )


def model_form_for(model, instance=None):
    if model is User:
        return DashboardUserChangeForm if instance else DashboardUserCreationForm
    if model is Group:
        return modelform_factory(Group, fields="__all__")

    widgets = {}
    if model is Post:
        widgets["content"] = SummernoteWidget()
    elif model is LegalPage:
        widgets["body"] = SummernoteWidget()
    return modelform_factory(model, fields="__all__", widgets=widgets)
