from datetime import datetime, timedelta
from django.http import JsonResponse
from django.db.models.functions import ExtractMonth
from django.db.models import Count
from rest_framework.views import APIView
from apps.cms_users.views import User
from apps.quizapp.models import QuizPlaySummery
from apps.report.models import RevenueReport
import calendar


class AudGraphAPIView(APIView):
    def get(self, request):
        current_date = datetime.now().date()
        previous_date = current_date - timedelta(days=1)

        monthly_data = []

        for month in range(1, current_date.month + 1):
            month_name = calendar.month_name[month]  # Get the name of the month

            active_user_count = User.objects.filter(last_login__date__month=month).count()
            active_player_count = QuizPlaySummery.objects.filter(date__month=month).values('msisdn').distinct().count()

            monthly_data.append({
                'month': month_name,
                'active_user_count': active_user_count,
                'active_player_count': active_player_count,
            })

        return JsonResponse(monthly_data, safe=False)



class RevenewGraphAPIView(APIView):
    def get(self, request):
        current_date = datetime.now().date()
        previous_date = current_date - timedelta(days=1)

        revenew_report = RevenueReport.objects.all().first()

        total_success_payment = revenew_report.SuccessPayment
        total_failed_payment = revenew_report.FailedPayment
        refund_payment = revenew_report.PaymentRefund

        paid_subscription = revenew_report.PaidSubscription
        renew_payment = revenew_report.RenewPayment
        churn = revenew_report.Churn

        # Combine the data into a single dictionary
        data = {
            'data1': {
                'total_success_payment': total_success_payment,
                'total_failed_payment': total_failed_payment,
                'refund_payment': refund_payment,
            },
            'data2': {
                'paid_subscription': paid_subscription,
                'renew_payment': renew_payment,
                'churn': churn,
            }
        }

        return JsonResponse(data)




class BaseGraphAPIView(APIView):

    def get(self, request):
        current_date = datetime.now().date()
        previous_date = current_date - timedelta(days=1)


        revenew_report = RevenueReport.objects.filter(date=current_date)
        if revenew_report.exists():
            revenew_report = revenew_report.first()
            organic_base = revenew_report.OrganicBase
            closing_base = revenew_report.ClosingBase
        else:
            organic_base = 0
            closing_base = 0
        
        adnet_base = closing_base - organic_base

        data = {
            'organic_base': organic_base,
            'adnet_base': adnet_base,
        }


        return JsonResponse(data)






