from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('quizapp', '0047_quizplayrecords_sub_topic_quizplaysummery_sub_topic_and_more')]
    operations = [
        migrations.AddIndex(model_name='participant', index=models.Index(
            fields=['msisdn', 'event', 'time_taken'], name='qp_user_event_time_idx')),
        migrations.AddIndex(model_name='quizplaysummery', index=models.Index(
            fields=['msisdn', 'date', 'event', 'portal'], name='qs_user_date_event_portal_idx')),
    ]
