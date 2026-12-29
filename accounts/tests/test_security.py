from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse


class LoginRedirectSecurityTestCase(TestCase):
    """Login must only honor a `next` redirect that is safe and same-host."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword')

    def _post_login(self, next_value):
        return self.client.post(
            '/accounts/login/',
            data={'username': 'testuser', 'password': 'testpassword', 'next': next_value},
            follow=False)

    def test_login_ignores_external_next(self):
        response = self._post_login('https://evil.example.com/phish')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['location'], reverse('beerdb_main'))

    def test_login_honors_internal_next(self):
        response = self._post_login(reverse('hops_list'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['location'], reverse('hops_list'))


class LogoutMethodTestCase(TestCase):
    """Logout is a state-changing action and must not happen on a GET."""

    def setUp(self):
        call_command('push_hop_to_index')
        self.user = User.objects.create_user(username='testuser', password='testpassword')

    def test_logout_requires_post(self):
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get('/accounts/logout/')
        self.assertEqual(response.status_code, 405)
        # The user must remain authenticated after a GET to the logout endpoint.
        response = self.client.get(reverse('hops_list'))
        self.assertIn('testuser', response.content.decode())
