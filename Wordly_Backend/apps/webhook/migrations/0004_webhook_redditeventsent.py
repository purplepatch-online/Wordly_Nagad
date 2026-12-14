from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("webhook", "0003_webhook_errorcode_webhook_frequency_and_more"),
    ]

    operations = [
        # Existing webhook rows predate Reddit tracking; do not backfill old payments.
        migrations.AddField(
            model_name="webhook",
            name="redditEventSent",
            field=models.BooleanField(default=True),
        ),
        migrations.AlterField(
            model_name="webhook",
            name="redditEventSent",
            field=models.BooleanField(default=False),
        ),
    ]
