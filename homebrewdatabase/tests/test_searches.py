from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from homebrewdatabase.search import IngredientSearchService
from .test_authorization import INGREDIENTS


search = IngredientSearchService.search


class CatalogSearch(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user('hiddenusername')
        for _, model, _, _, fields in INGREDIENTS:
            model.objects.create(user=cls.owner, **fields)

    def test_public_fields(self):
        for kind, model, _, _, fields in INGREDIENTS:
            for key in ('name', 'comments', *IngredientSearchService.catalogs[kind][1]):
                with self.subTest(kind=kind, field=key):
                    self.assertEqual(list(search(fields[key].upper(), kind)), [model.objects.get()])
        self.assertFalse(search('hiddenusername'))
        self.assertFalse(search('Medium', 'yeast'))  # flocculation was never searchable
        self.assertFalse(search('Amar', 'hop'))
        self.assertEqual(len(search('clean Reddish missing')), 2)

    def test_exact_filters(self):
        for kind, model, _, _, fields in INGREDIENTS:
            for key in IngredientSearchService.catalogs[kind][1]:
                self.assertEqual(list(search('', [kind], {key: fields[key]})), [model.objects.get()])
                self.assertFalse(search('', kind, {key: 'missing'}))

    def test_mixed_types_and_stable_order(self):
        for _, model, _, _, fields in INGREDIENTS:
            model.objects.update(name='Tie')
        self.assertEqual([row.__class__.__name__ for row in search()], ['Grain', 'Hop', 'Yeast'])
        self.assertEqual(len(search(types=['hop', 'grain'])), 2)

    def test_pagination_and_links(self):
        for kind, model, _, _, fields in INGREDIENTS:
            model.objects.bulk_create([
                model(user=self.owner, **dict(fields, name='Harvest ' + str(i if kind == 'yeast' else i // 2)))
                for i in range(13)
            ])
            expected = list(model.objects.filter(name__startswith='Harvest').order_by('-name', 'pk'))
            self.assertEqual(list(search('Harvest', kind, {}, '-name', 1)), expected[:10])
            self.assertEqual(list(search('Harvest', kind, {}, '-name', 2)), expected[10:])
            path = reverse(kind + 's_list')
            first = self.client.get(path, {'query': 'Harvest'})
            self.assertContains(first, '?query=Harvest&amp;page=2')
            self.assertNotContains(first, fields['name'])
            second = self.client.get(path, {'query': 'Harvest', 'page': '2'})
            self.assertContains(second, 'Previous')
            self.assertEqual(len(second.context['page_obj']), 3)
        self.assertEqual(len(search('Harvest', page=4)), 9)

    def test_invalid_input(self):
        for args in [dict(types=[]), dict(types='user'), dict(filters={'user__username': 'a'}),
                     dict(sort='user'), dict(page=False), dict(query='x ' * 21)]:
            with self.assertRaises(ValueError):
                search(**args)
        for data in [{'page': v} for v in ['0', '2', '-1', 'a', '1' * 100]] + [
                {'query': 'a' * 201}, {'query': '\x00'}]:
            self.assertContains(self.client.get(reverse('hops_list'), data),
                                'choose an existing page', status_code=400)

    def test_empty_and_literal_input(self):
        response = self.client.get(reverse('hops_list'), {'query': '<script>"&'})
        self.assertContains(response, 'No ingredients found')
        self.assertContains(response, '&lt;script&gt;&quot;&amp;')

    def test_writes_are_immediately_visible(self):
        for kind, model, _, _, fields in INGREDIENTS:
            row = model.objects.create(user=self.owner, **dict(fields, name='Fresh'))
            self.assertEqual(list(search('fresh', kind)), [row])
            row.name = 'Changed'
            row.save()
            self.assertFalse(search('fresh', kind))
            self.assertEqual(list(search('changed', kind)), [row])
            row.delete()
            self.assertFalse(search('changed', kind))


class LegacyParity(TestCase):
    def test_replay_normalized_m2_hits(self):
        import json
        from pathlib import Path

        user = User.objects.create_user('fixture')
        for _, model, _, _, fields in INGREDIENTS:
            model.objects.bulk_create([
                model(pk=i + 1, user=user, **dict(
                    fields, name=f"{fields['name']} {12-i:02}",
                    comments='Citrus' if i % 2 else 'Herbal'))
                for i in range(13)
            ])
        baseline = Path(__file__).with_name('catalog_baseline.json')
        cases = json.loads(baseline.read_text())
        self.assertEqual(len(cases), 26)
        for case, expected in cases.items():
            with self.subTest(case=case):
                kind, query, filters, sort, page = json.loads(case)
                self.assertEqual([row.pk for row in search(query, kind, filters, sort, page)],
                                 expected)


class CatalogBoundaries(TestCase):
    def test_long_comments_preserve_storage_and_other_results(self):
        owner = User.objects.create_user('brewer')
        _, model, _, _, fields = INGREDIENTS[0]
        comments = 'Citrus ' + ' '.join(f'item{i}' for i in range(110000)) + ' distant'
        long_row = model.objects.create(user=owner, **dict(fields, comments=comments))
        other = model.objects.create(user=owner, **dict(fields, name='Cascade'))
        self.assertEqual(list(search('Cascade', 'hop')), [other])
        self.assertEqual(list(search('Citrus', 'hop')), [long_row])
        self.assertFalse(search('distant', 'hop'))
        long_row.refresh_from_db()
        self.assertEqual(long_row.comments, comments)

    def test_invalid_form_links_return_to_catalogue(self):
        owner = User.objects.create_user('brewer')
        self.client.force_login(owner)
        for kind, model, update, _, fields in INGREDIENTS:
            rows = model.objects.bulk_create([
                model(user=owner, **dict(fields, name=f'Harvest {i}')) for i in range(11)
            ])
            for route in (reverse('add' + kind + 's'), reverse(update, args=[rows[0].pk])):
                response = self.client.post(route, {'name': ''})
                self.assertContains(response, reverse(kind + 's_list') + '?query=&amp;page=2')

    def test_invalid_edit_preserves_filtered_page_and_retry_link(self):
        from django.utils.html import escape

        owner = User.objects.create_user('brewer')
        self.client.force_login(owner)
        for kind, model, update, _, fields in INGREDIENTS:
            with self.subTest(kind=kind):
                model.objects.create(user=owner, **dict(fields, name='Excluded'))
                rows = model.objects.bulk_create([
                    model(user=owner, **dict(fields, name=f'Harvest {i:02}')) for i in range(11)
                ])
                params = {'query': 'Harvest &', 'page': '2'}
                catalog = self.client.get(reverse(kind + 's_list'), params)
                edit = reverse(update, args=[rows[-1].pk], query=params)
                link = f'href="{escape(edit)}"'
                self.assertContains(catalog, link)
                modal = self.client.get(edit)
                self.assertContains(modal, f'action="{escape(edit)}"')
                failed = self.client.post(edit, {'name': ''})
                self.assertContains(failed, 'validation_errors')
                self.assertContains(failed, link)
                self.assertEqual(list(failed.context['page_obj']), [rows[-1]])
                self.assertEqual(failed.context['query'], params['query'])
