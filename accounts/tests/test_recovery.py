from urllib.parse import urlsplit

from django.contrib.auth.models import User
from django.core import mail
from django.test import Client, TestCase
from django.urls import reverse


class AccountFlows(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('brewer', 'brew@example.org', 'original-pass')

    def test_recovery_is_private_and_single_use(self):
        url = reverse('password_reset')
        User.objects.create_user('inactive', 'inactive@example.org', 'unused', is_active=False)
        for address in ['unknown@example.org', 'inactive@example.org', self.user.email]:
            response = self.client.post(url, {'email': address})
            self.assertRedirects(response, reverse('password_reset_done'))
            self.assertNotContains(self.client.get(response.url), address)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.user.email])
        link = next(line for line in mail.outbox[0].body.splitlines() if line.startswith('http'))
        path = urlsplit(link).path
        confirm = self.client.get(path)
        self.assertEqual(confirm.status_code, 302)
        self.assertNotIn(path.split('/')[-2], confirm.url)
        password = 'Different-strong-phrase-194'
        result = self.client.post(confirm.url, {'new_password1': password, 'new_password2': password})
        self.assertRedirects(result, reverse('password_reset_complete'))
        self.assertFalse(self.client.get(path).context['validlink'])
        self.assertTrue(self.client.login(username='brewer', password=password))

    def test_csrf_enforced(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        for name in ['login', 'logout', 'register', 'password_reset']:
            self.assertEqual(client.post(reverse(name)).status_code, 403)

    def test_admin_creates_user_who_can_login(self):
        admin = User.objects.create_superuser('manager', 'manager@example.org', 'admin-test')
        self.client.force_login(admin)
        password = 'Coffee-porter-1507'
        result = self.client.post(reverse('admin:auth_user_add'), {
            'username': 'assistant', 'password1': password, 'password2': password, '_save': 'Save',
        })
        self.assertEqual(result.status_code, 302)
        self.client.logout()
        self.assertTrue(self.client.login(username='assistant', password=password))

    def test_missing_login_fields_and_next(self):
        self.assertEqual(self.client.post(reverse('login'), {}).status_code, 200)
        response = self.client.post(reverse('login'), {'username': 'brewer', 'password': 'original-pass'})
        self.assertEqual(response.url, reverse('beerdb_main'))

    def test_delivery_failure_is_private(self):
        from unittest.mock import patch
        with patch('django.core.mail.EmailMultiAlternatives.send', side_effect=OSError):
            result = self.client.post(reverse('password_reset'), {'email': self.user.email})
        self.assertRedirects(result, reverse('password_reset_done'))

    def test_recovery_uses_stored_address(self):
        self.client.post(reverse('password_reset'), {'email': self.user.email.upper()})
        self.assertEqual(mail.outbox[0].to, [self.user.email])
