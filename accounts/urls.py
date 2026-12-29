from django.conf.urls import url

from django.contrib.auth import views as auth
from django.urls import path

from . import views
from .forms import RecoveryForm


urlpatterns = [
    url(r'^login/$', views.AccountLogin.as_view(), name='login'),
    url(r'^logout/$', views.logout, name='logout'),
    url(r'^register/$', views.register, name='register'),
    path('password_reset/', auth.PasswordResetView.as_view(
        form_class=RecoveryForm,
        template_name='accounts/recovery.html',
        email_template_name='accounts/reset_email.txt',
        subject_template_name='accounts/reset_subject.txt'), name='password_reset'),
    path('password_reset/done/', auth.PasswordResetDoneView.as_view(
        template_name='accounts/recovery.html'), name='password_reset_done'),
    path('reset/done/', auth.PasswordResetCompleteView.as_view(
        template_name='accounts/recovery.html'), name='password_reset_complete'),
    path('reset/<uidb64>/<token>/', auth.PasswordResetConfirmView.as_view(
        template_name='accounts/recovery.html'), name='password_reset_confirm'),
]
