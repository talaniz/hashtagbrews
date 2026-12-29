"""Keep the temporary legacy client on a loopback-only service."""
from django.conf import settings
from elasticsearch import Elasticsearch, RequestsHttpConnection


class LoopbackConnection(RequestsHttpConnection):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.session.trust_env = False


def search_client():
    return Elasticsearch(
        [{'host': '127.0.0.1', 'port': settings.SEARCH_PORT}],
        connection_class=LoopbackConnection,
    )
