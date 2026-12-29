from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from homebrewdatabase.models import Hop, Grain, Yeast


# (label, model, update url name, delete url name, required create fields)
INGREDIENTS = [
    ('hop', Hop, 'updatehops', 'deletehops', {
        'name': 'Amarillo', 'min_alpha_acid': 8.0, 'max_alpha_acid': 11.0,
        'country': 'USA', 'comments': 'Aroma and bittering'}),
    ('grain', Grain, 'updategrains', 'deletegrains', {
        'name': 'Carared', 'degrees_lovibond': 24.0, 'specific_gravity': 1.032,
        'grain_type': 'GRN', 'comments': 'Reddish brown'}),
    ('yeast', Yeast, 'updateyeasts', 'deleteyeasts', {
        'name': 'WLP001 California Ale', 'lab': 'White Labs', 'yeast_type': 'Ale',
        'yeast_form': 'Liquid', 'min_temp': 68, 'max_temp': 73, 'attenuation': 76,
        'flocculation': 'Medium', 'comments': 'Clean'}),
]


class IngredientAuthorizationTestCase(TestCase):
    """Access-boundary tests for ingredient edit/delete views.

    Editing and deleting are mutating operations on user-owned records. They
    must require authentication and be scoped to the record owner, returning a
    non-enumerating response for unauthorized objects.
    """

    def setUp(self):
        # Model .save() indexes into Elasticsearch; ensure the indices exist.
        call_command('push_hop_to_index')
        call_command('push_grain_to_index')
        call_command('push_yeast_to_index')
        self.owner = User.objects.create_user(username='owner', password='owner-pass')
        self.other = User.objects.create_user(username='other', password='other-pass')

    def _create(self, model, fields):
        return model.objects.create(user=self.owner, **fields)

    def test_anonymous_user_is_redirected_from_edit(self):
        for label, model, update_name, _delete_name, fields in INGREDIENTS:
            with self.subTest(ingredient=label):
                record = self._create(model, fields)
                response = self.client.get(reverse(update_name, kwargs={'pk': record.pk}))
                self.assertEqual(response.status_code, 302, msg=label)
                self.assertIn('/accounts/login/', response['location'], msg=label)

    def test_anonymous_user_is_redirected_from_delete(self):
        for label, model, _update_name, delete_name, fields in INGREDIENTS:
            with self.subTest(ingredient=label):
                record = self._create(model, fields)
                response = self.client.get(reverse(delete_name, kwargs={'pk': record.pk}))
                self.assertEqual(response.status_code, 302, msg=label)
                self.assertIn('/accounts/login/', response['location'], msg=label)

    def test_user_cannot_edit_another_users_record(self):
        self.client.login(username='other', password='other-pass')
        for label, model, update_name, _delete_name, fields in INGREDIENTS:
            with self.subTest(ingredient=label):
                record = self._create(model, fields)
                response = self.client.get(reverse(update_name, kwargs={'pk': record.pk}))
                self.assertEqual(response.status_code, 404, msg=label)

    def test_user_cannot_delete_another_users_record(self):
        self.client.login(username='other', password='other-pass')
        for label, model, _update_name, delete_name, fields in INGREDIENTS:
            with self.subTest(ingredient=label):
                record = self._create(model, fields)
                response = self.client.post(reverse(delete_name, kwargs={'pk': record.pk}))
                self.assertEqual(response.status_code, 404, msg=label)
                self.assertTrue(model.objects.filter(pk=record.pk).exists(), msg=label)

    def test_owner_can_edit_own_record(self):
        self.client.login(username='owner', password='owner-pass')
        for label, model, update_name, _delete_name, fields in INGREDIENTS:
            with self.subTest(ingredient=label):
                record = self._create(model, fields)
                response = self.client.get(reverse(update_name, kwargs={'pk': record.pk}))
                self.assertEqual(response.status_code, 200, msg=label)

    def test_write_boundaries(self):
        from django.test import Client
        protected = Client(enforce_csrf_checks=True)
        protected.force_login(self.owner)
        self.client.force_login(self.other)
        for label, model, update, delete, fields in INGREDIENTS:
            record = self._create(model, fields)
            for route in (update, delete):
                path = reverse(route, kwargs={'pk': record.pk})
                self.assertEqual(protected.post(path, fields).status_code, 403)
                self.assertEqual(self.client.post(path, fields).status_code, 404)
                self.assertTrue(model.objects.filter(pk=record.pk, user=self.owner).exists())


class CatalogControls(TestCase):
    def test_only_owner_sees_actions_even_when_index_is_stale(self):
        from unittest.mock import patch
        owner = User.objects.create_user('owner')
        other = User.objects.create_user('other')
        self.client.force_login(owner)
        for label, model, update, delete, fields in INGREDIENTS:
            with self.subTest(ingredient=label):
                model.objects.bulk_create([
                    model(pk=101, user=owner, **fields),
                    model(pk=102, user=other, **dict(fields, name='Other')),
                ])
                hits = [{'_id': str(pk), '_source': {'name': name, 'user': 'owner'}}
                        for pk, name in [(101, 'Mine'), (102, 'Other')]]
                with patch('homebrewdatabase.views.es_client.search',
                           return_value={'hits': {'hits': hits}}):
                    response = self.client.get(reverse(label + 's_list'))
                self.assertContains(response, 'Other')
                for route in [update, delete]:
                    self.assertContains(response, reverse(route, args=[101]))
                    self.assertNotContains(response, reverse(route, args=[102]))
