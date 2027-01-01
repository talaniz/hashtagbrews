from decimal import Decimal

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse

from .test_authorization import INGREDIENTS


class InventoryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user('owner')
        cls.other = User.objects.create_user('other')
        cls.items = {kind: model.objects.create(user=cls.other, **fields)
                     for kind, model, _, _, fields in INGREDIENTS}

    def setUp(self):
        self.client.force_login(self.owner)
        self.listing = reverse('inventory')

    def add(self, kind='hop', quantity='1', unit='g'):
        return self.client.post(reverse('stock_add', args=[kind, self.items[kind].pk]),
                                {'quantity': quantity, 'unit': unit, 'owner': self.other.pk})

    def test_persistence_and_removal(self):
        for kind, item in self.items.items():
            unit = 'pack' if kind == 'yeast' else 'oz'
            self.assertRedirects(self.add(kind, '3', unit), self.listing)
            row = self.owner.stock.get(kind=kind)
            self.assertEqual(row.source_id, item.pk)
            self.assertEqual(row.name, item.name)
            edit = reverse('stock_edit', args=[row.pk])
            self.assertRedirects(self.client.post(edit, {'quantity': '2', 'unit': unit,
                                                         'owner': self.other.pk}), self.listing)
            self.client.logout()
            self.client.force_login(self.owner)
            row.refresh_from_db()
            self.assertEqual((row.owner, row.quantity, row.unit), (self.owner, 2, unit))
            self.assertContains(self.client.get(self.listing), item.name)
            self.assertRedirects(self.client.post(reverse('stock_remove', args=[row.pk])), self.listing)
            self.assertFalse(self.owner.stock.exists())
            self.assertEqual(type(item).objects.get(pk=item.pk).name, item.name)

    def test_integrity(self):
        for value in ('0', '999999999.999', '0.001'):
            self.assertEqual(self.add(quantity=value).status_code, 302)
        self.assertCountEqual(self.owner.stock.values_list('quantity', flat=True),
                              [0, Decimal('999999999.999'), Decimal('0.001')])
        for value in ('', 'NaN', '-1', '1.0001', '1000000000', 'bad', 'Infinity'):
            self.assertContains(self.add(quantity=value), 'errorlist')
        for kind, unit in [('hop', 'pack'), ('grain', 'ml'), ('yeast', 'oz'), ('yeast', 'pack')]:
            self.assertContains(self.add(kind, '1.5', unit), 'errorlist')
        row = self.owner.stock.get(quantity=0)
        self.assertContains(self.client.post(reverse('stock_edit', args=[row.pk]),
                                            {'quantity': '-1', 'unit': 'g'}), 'errorlist')
        row.refresh_from_db()
        self.assertEqual(row.quantity, 0)
        for change in [{'quantity': -1}, {'unit': 'pack'}, {'kind': 'yeast', 'unit': 'pack', 'quantity': 1.5}]:
            with self.assertRaises(IntegrityError), transaction.atomic():
                self.owner.stock.update(**change)
        self.assertEqual(self.owner.stock.count(), 3)
        self.items['hop'].delete()
        self.assertEqual(self.owner.stock.count(), 3)

    def test_privacy_and_methods(self):
        self.add()
        row = self.owner.stock.get()
        other = Client()
        other.force_login(self.other)
        secure = Client(enforce_csrf_checks=True)
        secure.force_login(self.owner)
        data = {'quantity': '5', 'unit': 'g'}
        self.assertNotContains(other.get(self.listing, {'q': row.name}), row.name + '</h2>')
        self.assertFalse(other.get(self.listing).context['rows'])
        self.assertEqual(Client().get(self.listing).status_code, 302)
        for route in ('stock_edit', 'stock_remove', 'stock_add'):
            args = ['hop', self.items['hop'].pk] if route == 'stock_add' else [row.pk]
            url = reverse(route, args=args)
            self.assertEqual(Client().post(url, data).status_code, 302)
            self.assertEqual(secure.post(url, data).status_code, 403)
            self.assertEqual(self.client.put(url).status_code, 405)
            self.assertEqual(self.client.get(url).status_code, 405 if route == 'stock_remove' else 200)
            if route != 'stock_add':
                self.assertEqual(other.post(url, data).status_code, 404)
                self.assertEqual(other.get(url).status_code, 405 if route == 'stock_remove' else 404)
        self.assertEqual(self.owner.stock.get().quantity, 1)
        self.assertFalse(self.other.stock.exists())
        for kind, pk in [('unknown', 1), ('hop', 999999)]:
            self.assertEqual(self.client.post(reverse('stock_add', args=[kind, pk]), data).status_code, 404)

    def test_combined_search(self):
        self.add()
        self.add('grain')
        self.add('yeast', '1', 'pack')
        for kind, item in self.items.items():
            response = self.client.get(self.listing, {'q': item.name[:4].upper(), 'kind': kind})
            self.assertEqual([r.name for r in response.context['rows']], [item.name])
        self.assertContains(self.client.get(self.listing, {'kind': 'grain', 'q': 'Amarillo'}),
                            'No matching stock')
        self.assertEqual(self.client.get(self.listing, {'kind': 'bad'}).status_code, 400)
