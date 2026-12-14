from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('webhook', '0006_initialize_snapeventsent')]

    operations = [
        migrations.CreateModel(
            name='WebhookInbox',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('event_key', models.CharField(max_length=64, unique=True)),
                ('payload', models.JSONField()),
                ('target', models.CharField(default='pending', max_length=16)),
                ('processed_at', models.DateTimeField(blank=True, null=True)),
                ('received_at', models.DateTimeField(auto_now_add=True)),
                ('attempts', models.PositiveIntegerField(default=0)),
                ('last_error', models.TextField(blank=True, default='')),
            ],
        ),
    ]
