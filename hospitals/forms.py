from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db.models import Q
from .models import Hospital, HospitalSettings, HospitalTemplate

User = get_user_model()


class HospitalTemplateForm(forms.ModelForm):
    class Meta:
        model = HospitalTemplate
        fields = [
            "name", "template_code", "description",
            "preview_image", "is_active",
        ]


class HospitalForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["template"].queryset = HospitalTemplate.objects.filter(
            is_active=True,
        ).order_by("name")

    class Meta:
        model = Hospital
        fields = [
            "name", "registration_number", "email", "phone",
            "address", "city", "state", "country", "postal_code",
            "template", "status",
        ]


class HospitalSettingsForm(forms.ModelForm):
    class Meta:
        model = HospitalSettings
        fields = [
            "timezone", "currency",
            "appointment_duration_minutes",
            "allow_online_appointments",
        ]


class HospitalAdminCreateForm(forms.Form):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    password = forms.CharField(
        widget=forms.PasswordInput,
        min_length=8,
        required=True,
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        required=True,
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(Q(email__iexact=email) | Q(username__iexact=email)).exists():
            raise forms.ValidationError("A user account with this email already exists.")
        return email

    def clean_password(self):
        password = self.cleaned_data.get("password")
        if password:
            validate_password(password)
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match.")
        return cleaned_data