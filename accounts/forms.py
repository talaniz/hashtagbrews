from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, BaseUserCreationForm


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


class RegisterForm(BaseUserCreationForm):
    """Registration form, subclassed for form formatting."""

    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password1 = forms.CharField(strip=False, widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(strip=False, widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta(BaseUserCreationForm.Meta):
        fields = ('username', 'email')

    def clean_password1(self):
        password = self.cleaned_data['password1']
        if not password.strip():
            raise forms.ValidationError('Enter a password that is not all whitespace.')
        return password
