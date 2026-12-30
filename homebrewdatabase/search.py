"""PostgreSQL catalogue search. Never interpret user input as query syntax."""
from functools import reduce
from operator import or_

from django.contrib.postgres.search import SearchQuery, SearchVector
from django.core.paginator import Paginator
from django.db.models import Value
from django.db.models.functions import Left

from .models import Grain, Hop, Yeast


class IngredientSearchService:
    catalogs = {
        'hop': (Hop, ('country',)),
        'grain': (Grain, ('grain_type',)),
        'yeast': (Yeast, ('lab', 'yeast_type', 'yeast_form')),
    }

    @classmethod
    def search(cls, query='', types=None, filters=None, sort='name', page=1):
        """Return a Django Page of ingredients. Filters must apply to every type."""
        if types is None:
            types = list(cls.catalogs)
        if isinstance(types, str):
            types = [types]
        if not isinstance(types, (list, tuple)) or not types or any(
                not isinstance(t, str) or t not in cls.catalogs for t in types):
            raise ValueError('Unknown catalogue')
        if not isinstance(query, str) or len(query) > 200 or '\x00' in query:
            raise ValueError('Invalid query')
        if sort not in ('name', '-name'):
            raise ValueError('Invalid order')
        if isinstance(page, str) and page.isascii() and page.isdecimal() and len(page) <= 9:
            page = int(page)
        if type(page) is not int or not 1 <= page <= 999999999:
            raise ValueError('Invalid page')
        if filters is None:
            filters = {}
        if not isinstance(filters, dict) or any(
                not isinstance(v, str) or len(v) > 200 or '\x00' in v
                for v in filters.values()):
            raise ValueError('Invalid filters')

        terms = query.split()
        if len(terms) > 20:
            raise ValueError('Too many terms')
        if terms:
            expression = reduce(or_, (SearchQuery(t, config='simple') for t in terms))
        matches = {}
        for kind in types:
            model, fields = cls.catalogs[kind]
            if not filters.keys() <= set(fields):
                raise ValueError('Invalid filter field')
            rows = model.objects.filter(**filters)
            if terms:
                # Keep even high-cardinality legacy comments below the 1 MiB vector limit.
                vector = SearchVector('name', Left('comments', 16000), *fields, config='simple')
                rows = rows.alias(document=vector).filter(document=expression)
            matches[kind] = rows

        if len(matches) == 1:
            return Paginator(rows.order_by(sort, 'pk'), 10).page(page)

        # Page across catalogues in SQL before loading the selected model instances.
        first, *others = [
            qs.values('pk', 'name', kind=Value(kind)) for kind, qs in matches.items()
        ]
        keys = first.union(*others, all=True).order_by(sort, 'kind', 'pk')
        result = Paginator(keys, 10).page(page)
        selected = list(result.object_list)
        records = {
            (kind, pk): row for kind, qs in matches.items()
            for pk, row in qs.in_bulk([k['pk'] for k in selected if k['kind'] == kind]).items()
        }
        result.object_list = [records[key] for k in selected
                              if (key := (k['kind'], k['pk'])) in records]
        return result
