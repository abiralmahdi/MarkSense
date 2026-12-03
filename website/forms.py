from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import ContactMessage, NewsletterSubscriber


INPUT = "form-control"


class ContactForm(forms.ModelForm):
    # Honeypot: real users never fill this hidden field.
    website = forms.CharField(required=False, widget=forms.HiddenInput)
    consent = forms.BooleanField(
        required=True,
        label="I agree to MarkSense storing my details to respond to this enquiry.",
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
        error_messages={
            "required": "Please confirm that we may contact you about this enquiry."
        },
    )

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "company", "interest", "message"]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": INPUT, "placeholder": "Your full name", "autocomplete": "name"}
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": INPUT,
                    "placeholder": "you@company.com",
                    "autocomplete": "email",
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "class": INPUT,
                    "placeholder": "+92 300 0000000",
                    "autocomplete": "tel",
                }
            ),
            "company": forms.TextInput(
                attrs={
                    "class": INPUT,
                    "placeholder": "Company or organisation",
                    "autocomplete": "organization",
                }
            ),
            "interest": forms.Select(attrs={"class": "form-select"}),
            "message": forms.Textarea(
                attrs={
                    "class": INPUT,
                    "rows": 5,
                    "placeholder": "Tell us about your sites, assets or the challenge you are solving…",
                }
            ),
        }

    def clean_website(self):
        value = self.cleaned_data.get("website")
        if value:
            raise forms.ValidationError("Spam detected.")
        return value

    def clean_message(self):
        message = self.cleaned_data.get("message", "").strip()
        if len(message) < 15:
            raise forms.ValidationError("Please share a little more detail (at least 15 characters).")
        return message


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = NewsletterSubscriber
        fields = ["email"]
        widgets = {
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Work email address",
                    "aria-label": "Email address",
                }
            )
        }


class StaffAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Username",
                "autocomplete": "username",
                "autofocus": True,
            }
        )
    )
    password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Password",
                "autocomplete": "current-password",
            }
        ),
    )
