from django.core.management.base import BaseCommand
from django.db import connection
from datetime import datetime, timedelta

from apps.report.models import DisbursmentData


class Command(BaseCommand):
    help = 'Process past disbursement data and store it in DisbursmentData'

    def handle(self, *args, **kwargs):
        start_date = datetime(2024, 1, 1)  # Fixed start date
        end_date = datetime(2024, 10, 16)   # Fixed end date
        event_id = 34  # Fixed event ID

        current_date = start_date

        while current_date <= end_date:
            with connection.cursor() as cursor:
                try:
                    # Call the Disbursment stored procedure for the current date
                    cursor.callproc('Disbursment', [current_date.date(), current_date.date(), event_id])

                    # Fetch all results from the stored procedure
                    results = cursor.fetchall()

                    # If the stored procedure has multiple result sets, make sure to process all sets
                    while cursor.nextset():
                        pass

                    # Insert each row into DisbursmentData
                    for row in results:
                        user_id, max_score, min_time, play_date, msisdn, cash_disbursment = row

                        # Either skip duplicates or update them, as discussed before
                        DisbursmentData.objects.update_or_create(
                            user_id=user_id,
                            play_date=play_date,
                            defaults={
                                'max_score': max_score,
                                'min_time': min_time,
                                'msisdn': msisdn,
                                'cashDisbursment': cash_disbursment
                            }
                        )

                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"Error processing date {current_date}: {e}"))

                finally:
                    # Always close the cursor to avoid "commands out of sync" issues
                    cursor.close()

            current_date += timedelta(days=1)  # Move to the next day

        self.stdout.write(self.style.SUCCESS('Successfully processed disbursement data.'))



