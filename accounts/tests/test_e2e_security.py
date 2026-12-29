import requests
from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import LiveServerTestCase

from homebrewdatabase.models import Hop


class SecurityEndToEndTestCase(LiveServerTestCase):
    """Full-stack walkthrough over a live HTTP server.

    Exercises the real URL router, middleware, CSRF protection, and views
    against a live server backed by PostgreSQL + Elasticsearch, verifying each
    security fix at the HTTP boundary rather than through the in-process test
    client.
    """

    def setUp(self):
        call_command('push_hop_to_index')
        self.alice = User.objects.create_user(username='alice', password='alicepass')
        self.bob = User.objects.create_user(username='bob', password='bobpass')
        self.hop = Hop.objects.create(
            user=self.alice, name='E2E Cascade', min_alpha_acid=4.0,
            max_alpha_acid=6.0, country='USA', comments='e2e')

    def _request(self, cookies, method, path, **kwargs):
        # The Django 2.0.1 server handles one request per socket. Use a
        # new connection pool for each request and carry only the cookies.
        response = requests.request(
            method, self.live_server_url + path, cookies=cookies,
            allow_redirects=False, timeout=10, **kwargs)
        cookies.update(response.cookies)
        return response

    def _login(self, cookies, username, password, next_url):
        page = self._request(cookies, 'GET', '/accounts/login/')
        self.assertEqual(page.status_code, 200)
        return self._request(
            cookies, 'POST', '/accounts/login/',
            data={'username': username, 'password': password, 'next': next_url},
            headers={'X-CSRFToken': cookies['csrftoken']})

    def _logout(self, cookies):
        return self._request(
            cookies, 'POST', '/accounts/logout/',
            headers={'X-CSRFToken': cookies['csrftoken']})

    def test_walkthrough(self):
        edit_url = '/beerdb/edit/{}/hops/'.format(self.hop.pk)
        delete_url = '/beerdb/delete/{}/hops/'.format(self.hop.pk)

        # Anonymous is redirected to login before touching edit/delete.
        resp = requests.get(self.live_server_url + edit_url, allow_redirects=False, timeout=10)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login/', resp.headers['Location'])

        resp = requests.get(self.live_server_url + delete_url, allow_redirects=False, timeout=10)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login/', resp.headers['Location'])

        # GET logout is refused.
        resp = requests.get(self.live_server_url + '/accounts/logout/', allow_redirects=False, timeout=10)
        self.assertEqual(resp.status_code, 405)

        # Unsafe next is ignored.
        s1 = requests.cookies.RequestsCookieJar()
        resp = self._login(s1, 'alice', 'alicepass', 'https://evil.example.com/phish')
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.headers['Location'], '/beerdb/')

        # Safe internal next is honored.
        s2 = requests.cookies.RequestsCookieJar()
        resp = self._login(s2, 'alice', 'alicepass', '/beerdb/hops/')
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.headers['Location'], '/beerdb/hops/')

        # A user cannot edit another user's record (non-enumerating 404).
        s3 = requests.cookies.RequestsCookieJar()
        self.assertEqual(self._login(s3, 'bob', 'bobpass', '').status_code, 302)
        resp = self._request(s3, 'GET', edit_url)
        self.assertEqual(resp.status_code, 404)

        # Logout requires POST and succeeds with a valid CSRF token.
        resp = self._logout(s3)
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.headers['Location'], '/')
