import logging

from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm

from registration.forms import RegistrationForm

class LoginForm(AuthenticationForm):
    """Login form, subclassed for form formatting."""

    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(strip=False, widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    def confirm_login_allowed(self, user):
        if not user.is_active:
            raise forms.ValidationError(
                self.error_messages['invalid_login'], code='invalid_login',
                params={'username': self.username_field.verbose_name})
        super().confirm_login_allowed(user)


class RegisterForm(RegistrationForm):
    """Registration form, subclassed for form formatting."""

    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password1 = forms.CharField(strip=False, widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(strip=False, widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    def clean_password1(self):
        password = self.cleaned_data['password1']
        if not password.strip():
            raise forms.ValidationError('Enter a password that is not all whitespace.')
        return password


class RecoveryForm(PasswordResetForm):
    def send_mail(self, subject_template_name, email_template_name, context,
                  from_email, to_email, html_email_template_name=None):
        # Django 2.0 otherwise sends to the submitted spelling of the address.
        try:
            super().send_mail(subject_template_name, email_template_name, context,
                              from_email, context['user'].email, html_email_template_name)
        except OSError:
            logging.getLogger(__name__).warning('Password reset delivery unavailable')
