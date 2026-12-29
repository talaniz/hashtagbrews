"""Preserve registration-redux's deletion behavior without loading the old app."""
from django.db import migrations


LINKS = (
    ('registration_registrationprofile', 'user_id', 'auth_user'),
    ('registration_supervisedregistrationprofile', 'registrationprofile_ptr_id',
     'registration_registrationprofile'),
)


def change_links(editor, action):
    connection = editor.connection
    if connection.vendor != 'postgresql':
        return
    quote = editor.quote_name
    with connection.cursor() as cursor:
        tables = set(connection.introspection.table_names(cursor))
        for table, column, parent in LINKS:
            if table not in tables:  # No legacy profiles on a fresh installation.
                continue
            constraints = connection.introspection.get_constraints(cursor, table)
            names = [name for name, info in constraints.items()
                     if info['columns'] == [column] and info['foreign_key'] == (parent, 'id')]
            if len(names) != 1:
                raise RuntimeError(f'Unexpected legacy foreign key on {table}.{column}')
            name = quote(names[0])
            editor.execute(
                f'ALTER TABLE {quote(table)} DROP CONSTRAINT {name}, '
                f'ADD CONSTRAINT {name} FOREIGN KEY ({quote(column)}) '
                f'REFERENCES {quote(parent)} (id) ON DELETE {action} '
                'DEFERRABLE INITIALLY DEFERRED'
            )


def forwards(apps, schema_editor):
    change_links(schema_editor, 'CASCADE')


def backwards(apps, schema_editor):
    change_links(schema_editor, 'NO ACTION')


class Migration(migrations.Migration):
    dependencies = [('auth', '0012_alter_user_first_name_max_length')]
    operations = [migrations.RunPython(forwards, backwards)]
