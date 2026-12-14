# The live database never had these tables although earlier migrations are marked applied there, so deleting a
# user (which cascades to DailySubscriptionCheck) failed. Create each table only where it is missing.
from django.db import migrations


def create_missing(apps, schema_editor, names):
    existing = {t.lower() for t in schema_editor.connection.introspection.table_names()}
    for name in names:
        model = apps.get_model(*name.split('.'))
        if model._meta.db_table.lower() not in existing:
            schema_editor.create_model(model)


class Migration(migrations.Migration):
    atomic = False
    dependencies = [('report', '0109_add_success_payment_fields')]
    operations = [migrations.RunPython(
        lambda apps, se: create_missing(apps, se, ['report.DailySubscriptionCheck', 'report.PaymentHistory']),
        migrations.RunPython.noop)]
