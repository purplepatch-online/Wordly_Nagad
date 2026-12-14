from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('report', '0108_alter_dailycharging_table'),
    ]

    operations = [
        migrations.AddField(
            model_name='dailycharging',
            name='successPayment35',
            field=models.IntegerField(default=0),
        ),
        migrations.AddField(
            model_name='dailycharging',
            name='successPayment25',
            field=models.IntegerField(default=0),
        ),
        migrations.AddField(
            model_name='dailycharging',
            name='successPayment5',
            field=models.IntegerField(default=0),
        ),
    ]
