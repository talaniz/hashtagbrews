from importlib import import_module
from unittest import skipUnless

from django.contrib.auth.models import User
from django.db import connection, transaction
from django.test import TransactionTestCase


@skipUnless(connection.vendor == 'postgresql', 'PostgreSQL migration')
class LegacyProfileMigration(TransactionTestCase):
    def test_profile_cascade_and_reverse(self):
        migration = import_module('accounts.migrations.0001_legacy_profile_cascades')
        profile = 'registration_registrationprofile'
        child = 'registration_supervisedregistrationprofile'
        # Roll back the fixture tables along with the schema changes.
        with transaction.atomic(), connection.cursor() as cursor:
            cursor.execute(f'CREATE TABLE {profile} (id integer PRIMARY KEY, '
                           'user_id integer UNIQUE REFERENCES auth_user(id))')
            cursor.execute(f'CREATE TABLE {child} (registrationprofile_ptr_id integer '
                           f'PRIMARY KEY REFERENCES {profile}(id))')
            with connection.schema_editor() as editor:
                migration.forwards(None, editor)
                migration.backwards(None, editor)
                cursor.execute("SELECT confdeltype FROM pg_constraint WHERE "
                               "conrelid IN (%s::regclass, %s::regclass) AND contype='f'",
                               [profile, child])
                self.assertEqual(cursor.fetchall(), [('a',), ('a',)])
                migration.forwards(None, editor)
            user = User.objects.create_user('legacy')
            cursor.execute(f'INSERT INTO {profile} VALUES (1, %s)', [user.pk])
            cursor.execute(f'INSERT INTO {child} VALUES (1)')
            user.delete()
            for table in (profile, child):
                cursor.execute(f'SELECT count(*) FROM {table}')
                self.assertEqual(cursor.fetchone(), (0,))
            transaction.set_rollback(True)
