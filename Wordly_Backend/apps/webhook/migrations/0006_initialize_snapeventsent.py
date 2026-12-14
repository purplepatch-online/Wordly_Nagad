from django.db import migrations
from datetime import timedelta
from django.utils import timezone


def mark_existing_webhooks_as_already_handled(apps, schema_editor):
    """Do not replay historical payments to Snap when CAPI is first deployed."""
    WebHook = apps.get_model("webhook", "WebHook")
    cutoff = timezone.now() - timedelta(days=6)
    WebHook.objects.using(schema_editor.connection.alias).filter(
        snapEventSent=False,
        paymentStatus="SUCCEEDED_PAYMENT",
        timeStamp__gte=cutoff,
    ).update(snapEventSent=True)


class Migration(migrations.Migration):

    dependencies = [
        ("webhook", "0005_webhook_snapeventsent"),
    ]

    operations = [
        migrations.RunPython(mark_existing_webhooks_as_already_handled, migrations.RunPython.noop),
    ]
