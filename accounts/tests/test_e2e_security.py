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

    def _session(self):
        session = requests.Session()
        self.addCleanup(session.close)
        # Keep cookies across requests without reusing a socket the legacy
        # Django test server may already have closed.
        session.headers['Connection'] = 'close'
        return session

    def _login(self, session, username, password, next_url):
        # Fetch the login page so Django issues the csrftoken cookie, then
        # submit with that token in the X-CSRFToken header (canonical
        # requests+Django CSRF pattern).
        session.get(self.live_server_url + '/accounts/login/')
        csrftoken = session.cookies.get('csrftoken', '')
        self.assertTrue(csrftoken, 'csrftoken cookie was not issued by the login page')
        return session.post(
            self.live_server_url + '/accounts/login/',
            data={'username': username, 'password': password, 'next': next_url},
            headers={'X-CSRFToken': csrftoken},
            allow_redirects=False)

    def _logout(self, session):
        session.get(self.live_server_url + '/beerdb/hops/')
        csrftoken = session.cookies.get('csrftoken', '')
        return session.post(
            self.live_server_url + '/accounts/logout/',
            data={},
            headers={'X-CSRFToken': csrftoken},
            allow_redirects=False)

    def test_walkthrough(self):
        edit_url = '/beerdb/edit/{}/hops/'.format(self.hop.pk)
        delete_url = '/beerdb/delete/{}/hops/'.format(self.hop.pk)

        # Anonymous is redirected to login before touching edit/delete.
        resp = requests.get(self.live_server_url + edit_url, allow_redirects=False)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login/', resp.headers['Location'])

        resp = requests.get(self.live_server_url + delete_url, allow_redirects=False)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/accounts/login/', resp.headers['Location'])

        # GET logout is refused.
        resp = requests.get(self.live_server_url + '/accounts/logout/', allow_redirects=False)
        self.assertEqual(resp.status_code, 405)

        # Unsafe next is ignored.
        s1 = self._session()
        resp = self._login(s1, 'alice', 'alicepass', 'https://evil.example.com/phish')
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.headers['Location'], '/beerdb/')

        # Safe internal next is honored.
        s2 = self._session()
        resp = self._login(s2, 'alice', 'alicepass', '/beerdb/hops/')
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.headers['Location'], '/beerdb/hops/')

        # A user cannot edit another user's record (non-enumerating 404).
        s3 = self._session()
        self.assertEqual(self._login(s3, 'bob', 'bobpass', '').status_code, 302)
        resp = s3.get(self.live_server_url + edit_url, allow_redirects=False)
        self.assertEqual(resp.status_code, 404)

        # Logout requires POST and succeeds with a valid CSRF token.
        resp = self._logout(s3)
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.headers['Location'], '/')
