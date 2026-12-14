from django.db import migrations, models


def copy_wordly_campaign_callback(apps, schema_editor):
    Campaign = apps.get_model("campaign", "Campaign")
    database = schema_editor.connection.alias
    source = (
        Campaign.objects.using(database)
        .select_related("vendor")
        .filter(pk=288)
        .first()
    )
    target = Campaign.objects.using(database).filter(pk=296).first()
    if not source or not source.vendor_id or not target:
        return

    # qcid 288 is the existing CPAlead implementation. Reuse its account-level
    # endpoint and click-id macro, but bind qcid 296 to its own external campaign.
    source_url = source.vendor.passback_url or ""
    old_campaign = "campaign_id=5547029"
    if "{click_id}" not in source_url or old_campaign not in source_url:
        return

    target.passback_url = source_url.replace(old_campaign, "campaign_id=5547076", 1)
    target.save(using=database, update_fields=["passback_url"])


class Migration(migrations.Migration):

    dependencies = [
        ("campaign", "0011_alter_campaign_service"),
    ]

    operations = [
        migrations.AddField(
            model_name="campaign",
            name="passback_url",
            field=models.URLField(blank=True, null=True),
        ),
        migrations.RunPython(copy_wordly_campaign_callback, migrations.RunPython.noop),
    ]
