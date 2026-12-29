from unittest.mock import patch

from django.test import SimpleTestCase

from homebrewdatabase.search import search_client


class LocalSearchTransport(SimpleTestCase):
    @patch.dict('os.environ', {'HTTP_PROXY': 'http://proxy.invalid:8080',
                               'NO_PROXY': '', 'no_proxy': ''})
    def test_loopback_does_not_inherit_proxy_settings(self):
        connection = search_client().transport.get_connection()
        settings = connection.session.merge_environment_settings(
            connection.host, {}, None, None, None)
        self.assertFalse(settings['proxies'])
