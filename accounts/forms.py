import logging

from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm

from registration.forms import RegistrationForm

class LoginForm(AuthenticationForm):
    """Login form, subclassed for form formatting."""

    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))


class RegisterForm(RegistrationForm):
    """Registration form, subclassed for form formatting."""

    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))


class RecoveryForm(PasswordResetForm):
    def send_mail(self, subject_template_name, email_template_name, context,
                  from_email, to_email, html_email_template_name=None):
        # Django 2.0 otherwise sends to the submitted spelling of the address.
        try:
            super().send_mail(subject_template_name, email_template_name, context,
                              from_email, context['user'].email, html_email_template_name)
        except OSError:
            logging.getLogger(__name__).warning('Password reset delivery unavailable')
