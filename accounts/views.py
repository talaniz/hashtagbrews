from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.urls import reverse
from django.http.response import HttpResponseRedirect
from django.shortcuts import render, redirect

from django.contrib.auth.views import LoginView
from django.views.decorators.http import require_POST

from accounts.forms import LoginForm, RegisterForm


class AccountLogin(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm

    def get_success_url(self):
        target = self.get_redirect_url()
        if target.startswith('/') and not target.startswith('//') and not any(
                c in target for c in ('\\', '\r', '\n', '\t')):
            return target
        return reverse('beerdb_main')


@require_POST
@login_required
def logout(request):
    auth_logout(request)
    return redirect('index')


def register(request):
    """Site registration form view."""
    register_form = RegisterForm(request.POST or None)

    if request.method == 'POST':
        if register_form.is_valid():
            user = register_form.save()
            user = authenticate(username=request.POST['username'],
                                password=request.POST['password1'])
            if user is not None:
                auth_login(request, user)
                return HttpResponseRedirect(reverse('beerdb_main'))
    return render(request, 'accounts/register.html', {'form': register_form})
