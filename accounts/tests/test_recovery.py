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

    def test_login_preserves_password_spaces(self):
        password = '  Spaced-porter-302  '
        self.user.set_password(password)
        self.user.save()
        for candidate, status in [(password.strip(), 200), (password, 302)]:
            response = self.client.post(reverse('login'), {
                'username': self.user.username, 'password': candidate})
            self.assertEqual(response.status_code, status)

    def test_login_failure_is_generic(self):
        User.objects.create_user('inactive', password='original-pass', is_active=False)
        errors = []
        for username in ['unknown', 'inactive', self.user.username]:
            response = self.client.post(reverse('login'), {
                'username': username, 'password': 'wrong'})
            self.assertEqual(response.status_code, 200)
            errors.append(list(response.context['form'].non_field_errors()))
        self.assertTrue(errors[0])
        self.assertEqual(errors, [errors[0]] * 3)

    def test_anonymous_logout_preserves_session(self):
        session = self.client.session
        session['marker'] = 'retained'
        session.save()
        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.session.get('marker'), 'retained')

    def test_registration_rejects_blank_password_without_trimming_valid_ones(self):
        data = {'username': 'porter', 'email': 'porter@example.org'}
        for password in [' ' * 16, ' \t\u2003' * 6]:
            response = self.client.post(reverse('register'), dict(
                data, password1=password, password2=password))
            self.assertEqual(response.status_code, 200)
            self.assertIn('password1', response.context['form'].errors)
            self.assertFalse(User.objects.filter(username='porter').exists())
        password = '  Spaced-porter-302  '
        response = self.client.post(reverse('register'), dict(
            data, password1=password, password2=password))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.get(username='porter').check_password(password))

    def test_registration_preserves_case_distinct_usernames(self):
        password = 'Different-strong-phrase-194'
        data = {'username': 'Brewer', 'email': 'different@example.org',
                'password1': password, 'password2': password}
        self.assertEqual(self.client.post(reverse('register'), data).status_code, 302)
        self.assertTrue(User.objects.get(username='Brewer').check_password(password))
        self.assertEqual(User.objects.filter(username__iexact='brewer').count(), 2)
        self.client.logout()
        duplicate = self.client.post(reverse('register'), data)
        self.assertIn('username', duplicate.context['form'].errors)
