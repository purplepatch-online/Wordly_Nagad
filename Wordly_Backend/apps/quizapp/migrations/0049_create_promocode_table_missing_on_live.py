# quizapp_promocode was never created on the live database although its migration is marked applied.
from django.db import migrations


def create_missing(apps, schema_editor):
    model = apps.get_model('quizapp', 'PromoCode')
    existing = {t.lower() for t in schema_editor.connection.introspection.table_names()}
    if model._meta.db_table.lower() not in existing:
        schema_editor.create_model(model)


class Migration(migrations.Migration):
    atomic = False
    dependencies = [('quizapp', '0048_gameplay_lookup_indexes')]
    operations = [migrations.RunPython(create_missing, migrations.RunPython.noop)]
