from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('webhook', '0007_webhookinbox')]

    operations = [
        migrations.AddIndex(
            model_name='webhookinbox',
            index=models.Index(fields=['processed_at', 'attempts', 'id'], name='wh_inbox_retry_idx'),
        ),
    ]
