from decouple import config
# import datetime
from datetime import date
from django.utils import timezone
from django.db.models import Sum
import datetime
from django.shortcuts import render
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.views.generic import TemplateView, UpdateView

from django.views.generic.list import ListView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from rest_framework import viewsets, status, request
from rest_framework.authentication import TokenAuthentication
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.reverse import reverse
from rest_framework.settings import api_settings
from rest_framework.views import APIView
from django.db import connection
from django.http import JsonResponse

from api.redeemedCode.serializers import RedeemDetailsSerializer

from apps.campaign.models import Campaign, Adnetwork, PORTAL_LIST
from apps.campaign.serializers import AdnetworkSerializer
from apps.cms.decorators import AllowedUsersMixin
from apps.cms.models import Rules, Company
from apps.quizapp.models import RedeemDetails
from apps.report.forms import FollowupLogForm, WinnerForm
from apps.report.models import Winner, ActivityLog, FollowupLog, RevenueReport, DisbursmentData, DailyWinner, \
    growthReport, WinnerInsight, WeeklyRevenueData, UpdatedWinnerInsight, DailyCharging
from apps.report.serializers import winnerSerializer, activitySerializer, SubscriptionSerializer, \
    RevenueReportSerializer, FollowupLogSerializer, DisbursmentDataSerializer, DailyWinnerSerializer, \
    CampaignReportSerializer, ArpuReportSerializer, ChurnSerializer, EarningFromChurnSerializer, \
    PlayerSurveyOnChurnSerializer, UserActivityOnChurnSerializer, ChurnSummarySerializer, GrowthReportSerializer, \
    WinnerInsightSerializer, UpdatedWinnerInsightSerializer
from apps.subscription.models import Subscriptions
from rest_framework.exceptions import ValidationError
import requests

# from .models import Questions, Rules, Company


# Create your views here.
from apps.webhook.models import WebHook
from helpers.helper import get_client_ip, get_winner_data
from helpers.views import get_date, result_all_to_object, get_previous_day

from django.conf import settings
from django.core.mail import send_mail
from datetime import datetime, timedelta
from datetime import datetime

def playerdataViewsOld(request):
    return render(request, "report/playerdata-winning.html")


class PlayerDataViews(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/playerdata-winning.html'
    context_object_name = 'playerdata'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        events = Rules.objects.filter(status='active', company_id__in=[15, 18], is_event=True)
        portals = Company.objects.filter(companyStatus='active')

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        context['events'] = events
        context['portals'] = portals

        return context


class PlayerDisbursmentData(ListView):
    model = DisbursmentData
    template_name = 'report/disbursment_data.html'  # Name of your template
    context_object_name = 'disbursment_data'  # Variable name to access in the template
    ordering = ['play_date']  # Optional: Order by play_date

    def get_queryset(self):
        # Optional: You can filter or modify the queryset here if needed
        return super().get_queryset()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # events = Rules.objects.filter(status='active')
        events = Rules.objects.all()

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        context['events'] = events

        return context


class PlayerDisbursmentApi(APIView):
    def get(self, request):
        # Retrieve query parameters
        event_id = request.GET.get('event_id')
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')

        # Start with all disbursement data
        disburs_data = DisbursmentData.objects.all()

        # Apply date filtering if both dates are provided
        if start_date and end_date:
            try:
                # Parse the dates to ensure they are in the correct format
                start_date = timezone.datetime.strptime(start_date, '%Y-%m-%d')
                end_date = timezone.datetime.strptime(end_date, '%Y-%m-%d') + timezone.timedelta(
                    days=1)  # Include the end date
                disburs_data = disburs_data.filter(play_date__gte=start_date, play_date__lt=end_date)
            except ValueError:
                return Response({'error': 'Invalid date format. Please use YYYY-MM-DD.'},
                                status=status.HTTP_400_BAD_REQUEST)

        # Apply event filtering if an event ID is provided
        if event_id:
            disburs_data = disburs_data.filter(event_id=event_id)

        # Serialize the data
        serializer = DisbursmentDataSerializer(disburs_data, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


class WinnerAPIView(APIView):
    def get(self, request):
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        event_id = request.GET.get('event_id')
        portal_id = request.GET.get('portal_id')

        winner_data = Winner.objects.all()

        if start_date and end_date:
            winner_data = winner_data.filter(date__gte=start_date, date__lte=end_date)

        if portal_id and event_id == "0":
            if portal_id == "18":
                winner_data = winner_data.filter(event_id__in=[67, 79])
            elif portal_id == "15":
                winner_data = winner_data.exclude(event_id__in=[67, 79])
        elif event_id and event_id != "0":
            winner_data = winner_data.filter(event_id=event_id)

        serializer = winnerSerializer(winner_data, many=True)
        return Response(serializer.data)


class WinnerViewSet(viewsets.ModelViewSet):
    queryset = Winner.objects.all()
    serializer_class = winnerSerializer
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        data = request.data.copy()
        if str(data.get('status')) == str(2):
            data['isPrizeGiven'] = 1

        serializer = self.get_serializer(instance, data=data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        data['winner'] = serializer.data.get('id')
        self.create_followup_log(data)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)

    def perform_update(self, serializer):
        serializer.save()

    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)

    def create_followup_log(self, data):
        followup_serializer = FollowupLogSerializer(data=data, many=False)
        followup_serializer.is_valid(raise_exception=True)
        followup_serializer.save()
        print(followup_serializer.data)


class ArpuRevenueViewSet(viewsets.ModelViewSet):
    serializer_class = ArpuReportSerializer
    http_method_names = ['get']
    queryset = RevenueReport.objects.none()  # This is not used since you're running raw SQL

    def get_queryset(self):
        return []  # No need for queryset, we're using raw SQL

    def list(self, request, *args, **kwargs):
        # Get today's date for default sDate and eDate
        today = datetime.today().date()

        # Fetch query parameters, with default values
        sDate = request.query_params.get('sDate', str(today))
        eDate = request.query_params.get('eDate', str(today))
        portal = request.query_params.get('portal', 0)

        # Validate date format (if required, can be enhanced)
        try:
            sDate = datetime.strptime(sDate, '%Y-%m-%d').date()
            eDate = datetime.strptime(eDate, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {"error": "Invalid date format. Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Validate required parameters
        if not sDate or not eDate:
            return Response(
                {"error": "Both sDate and eDate are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                if portal is None:
                    cursor.callproc('RevenueArpu', [sDate, eDate])
                else:
                    cursor.callproc('RevenueArpu', [sDate, eDate, portal])

                columns = [col[0] for col in cursor.description]
                result = cursor.fetchall()

            data = [dict(zip(columns, row)) for row in result]
            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class CampaignReportViewSet(viewsets.ModelViewSet):
    serializer_class = CampaignReportSerializer
    http_method_names = ['get']
    queryset = Campaign.objects.none()

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Fetch query parameters
        sDate = request.query_params.get('sDate')
        eDate = request.query_params.get('eDate')
        company_id = request.query_params.get('company_id')

        # Validate required parameters
        if not all([sDate, eDate]):
            return Response(
                {"error": "All parameters (sDate, eDate) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('CampaignReport', [sDate, eDate, company_id])
                columns = [col[0] for col in cursor.description]
                result = cursor.fetchall()
                print("Stored Procedure Result:", result)

            data = []

            for row in result:
                data.append(dict(zip(columns, row)))
            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ActivityLogViewSet(viewsets.ModelViewSet):
    authentication_classes = ()
    permission_classes = ()
    serializer_class = activitySerializer
    queryset = ActivityLog.objects.all()

    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        data['ip'] = get_client_ip(request)
        data['date']=datetime.now().strftime('%Y-%m-%d')
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        serializer.save()

    def get_success_headers(self, data):
        try:
            return {'Location': str(data[api_settings.URL_FIELD_NAME])}
        except (TypeError, KeyError):
            return {}


class ActivityDataViews(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    allowed_roles = ['admin']
    template_name = 'report/activity-report.html'
    context_object_name = 'activity'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        campaigns = Campaign.objects.filter(status='active')
        vendors = Adnetwork.objects.all()
        portals = PORTAL_LIST
        context['campaigns'] = campaigns
        context['vendors'] = vendors
        context['portals'] = portals
        return context


class ActivityAndCampaignAPIView(APIView):
    def get(self, request):
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        cid = request.GET.get('cid', 0)
        vendor_id = request.GET.get('vid', 0)
        service_id = request.GET.get('service_id', 0)

        if start_date and end_date:
            with connection.cursor() as cursor:
                cursor.callproc('UserActivityReportSP', [start_date, end_date, cid, vendor_id, service_id])
                results = cursor.fetchall()
                data = []
                columns = [col[0] for col in cursor.description]  # Extract the column names
                for row in results:
                    data.append(dict(zip(columns, row)))  # Convert each row to a dictionary
        else:
            data = []

        return JsonResponse(data, safe=False)


class SyncWinnerData(APIView):
    authentication_classes = ()
    permission_classes = ()

    def get(self, request):
        days = int(self.request.query_params.get('days', 1))
        company_id = int(self.request.query_params.get('company_id', 15))
        rules = Rules.objects.filter(status='active', company_id__in=[15, 18], is_event=True)
        # print(rules)
        for item in rules:
            data = get_winner_data(item.id, days, company_id)
            date = get_date(days)
            print('in rules loop : ', item.id, date, Winner.objects.filter(event=item, date=date))
            Winner.objects.filter(event=item, date=date).delete()
            serializer = winnerSerializer(data=data, many=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
        return Response({'OK'})


class RedeemDetailsAPIView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):

    def get(self, request):
        redeem_details = RedeemDetails.objects.all()
        serializer = RedeemDetailsSerializer(redeem_details, many=True)

        # Render a template from another app
        template_name = 'report/redeem_details_list.html'
        context = {'redeem_details': serializer.data}
        return render(request, template_name, context)


class PostbackDataViewsApi(APIView):
    def get(self, request):
        vendors = Adnetwork.objects.all()
        serializer = AdnetworkSerializer(vendors, many=True)

        today_date = datetime.today().strftime('%Y-%m-%d')

        if not request.GET:
            stored_procedure_result = self.call_stored_procedure(today_date)

            # Sending email with data
            send_mail(
                subject='Postback Report',
                message=f'Vendors: {serializer.data}\nStored Procedure Result: {stored_procedure_result}',
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[
                'ayon@digitalforgood.net',
                'tangina@digitalforgood.net',
                'zakir@digitalforgood.net',
                'azmain@digitalforgood.net',
                'mafijul@digitalforgood.net',
            ],
                auth_user=settings.EMAIL_HOST_USER,
                auth_password=settings.EMAIL_HOST_PASSWORD
            )

            return Response({
                'vendors': serializer.data,
                'stored_procedure_result': stored_procedure_result
            }, status=status.HTTP_200_OK)

    def call_stored_procedure(self, today_date):
        with connection.cursor() as cursor:
            cursor.callproc('Campaign_breakdown', [today_date, today_date, 0])
            result = cursor.fetchall()
            return result


class PostbackDataViews(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/postback_report.html'
    context_object_name = 'postback_report'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # campaigns = Campaign.objects.filter(status='active')
        vendors = Adnetwork.objects.all()
        portals = PORTAL_LIST
        context['vendors'] = vendors
        context['portals'] = portals

        # Get today's date
        today_date = datetime.today().strftime('%Y-%m-%d')

        if not self.request.GET:
            self.call_stored_procedure(context, today_date)

        return context

    def call_stored_procedure(self, context, today_date):
        # Your stored procedure call logic here
        with connection.cursor() as cursor:
            # cursor.callproc('Campaign_breakdown', [today_date, today_date, 0])
            cursor.callproc('PostbackSP', [today_date, today_date, 0, 15])
            # Fetch the results of the stored procedure
            result = cursor.fetchall()
            # Add the result to the context
            context['stored_procedure_result'] = result


class TournamentWinnerView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/tournament_winner.html'
    context_object_name = 'tournament_winner'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')

        # events = Rules.objects.filter(status='active')
        events = Rules.objects.all()

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        context['events'] = events

        return context


class PostbackAPIView(APIView):
    # authentication_classes = [JWTAuthentication]
    # permission_classes = [IsAuthenticated]

    def get(self, request):
        s_date = request.GET.get('s_date')
        e_date = request.GET.get('e_date')
        vendor_id = request.GET.get('vendor_id', 0)

        if s_date and e_date:
            postback_data = self.call_stored_procedure(s_date, e_date, vendor_id)

        return Response(postback_data)

    def call_stored_procedure(self, s_date, e_date, vendor_id=0):
        with connection.cursor() as cursor:
            cursor.callproc('Campaign_breakdown', [s_date, e_date, vendor_id])
            # result = cursor.fetchall()
            return result_all_to_object(cursor)


class TournamentWinnerAPIView(APIView):
    # authentication_classes = [JWTAuthentication]
    # permission_classes = [IsAuthenticated]

    def get(self, request):
        s_date = request.GET.get('s_date')
        e_date = request.GET.get('e_date')
        event_id = request.GET.get('event_id', 0)
        tournament_winner_data = None
        if s_date and e_date:
            tournament_winner_data = self.call_stored_procedure(s_date, e_date, event_id)

        return Response(tournament_winner_data)

    def call_stored_procedure(self, start_date, end_date, event_id=0):
        with connection.cursor() as cursor:
            cursor.callproc('cms_tournanet_winner', [start_date, end_date, event_id])
            # result = cursor.fetchall()
            return result_all_to_object(cursor)


# class CloneRevenueReportMailAPI(APIView):
#     template_name = 'report/mailRevenue.html'
#
#     def get(self, request):
#         today_date = datetime.today().date()
#         previous_date = today_date - timedelta(days=1)
#         data = RevenueReport.objects.filter(date=previous_date)
#
#         revenue_data = RevenueReportSerializer(data, many=True).data
#
#         context = {
#             'revenue_data': revenue_data,
#             "year": previous_date.year
#         }
#
#         # Render the HTML content from template
#         convert_to_html_content = render_to_string(
#             template_name=self.template_name,
#             context=context
#         )
#
#         plain_message = strip_tags(convert_to_html_content)
#
#         yo_send_it = send_mail(
#             subject="Revenue Report",
#             message=f'Vendors: {revenue_data}',
#             from_email=settings.EMAIL_HOST_USER,
#             recipient_list=[
#                 'filesweety08@gmail.com'
#                 # 'noor@purplepatch.online',
#                 # 'rafiqul.hasan@purplepatch.online',
#                 # 'mahbub.prog@gmail.com'
#
#             ],
#             auth_user=settings.EMAIL_HOST_USER,
#             auth_password=settings.EMAIL_HOST_PASSWORD,
#             html_message=convert_to_html_content,
#             fail_silently=True
#         )
#
#         return Response({
#             'vendors': revenue_data,
#         }, status=status.HTTP_200_OK)

class CloneRevenueReportMailAPI(APIView):
    template_name = 'report/mailRevenue.html'

    def get(self, request):
        today_date = datetime.today().date()
        previous_date = today_date - timedelta(days=1)

        # Fetch data from the database
        data = RevenueReport.objects.filter(date=previous_date)
        if not data.exists():
            return Response({
                'message': 'No data found for the specified date.'
            }, status=status.HTTP_404_NOT_FOUND)

        # Serialize the data
        revenue_data = RevenueReportSerializer(data, many=True).data

        # Metrics to display in the table
        table_rows = [
            {"label": "Succeed Payment", "field": "SuccessPayment"},
            {"label": "Paid Subscription", "field": "PaidSubscription"},
            {"label": "Renew Payment", "field": "RenewPayment"},
            {"label": "Opening Base", "field": "OpeningBase"},
            {"label": "Closing Base", "field": "ClosingBase"},
            {"label": "Churn", "field": "Churn"},
            {"label": "Total Subscription", "field": "Subscription"},
        ]

        # Pivot the data
        pivot_data = []
        for row in table_rows:
            pivot_row = {"label": row["label"]}
            for vendor in revenue_data:
                pivot_row[vendor["ServiceType"]] = vendor.get(row["field"], 0)
            pivot_data.append(pivot_row)

        # Pass pivoted data and service types to the template
        context = {
            "pivot_data": pivot_data,
            "service_types": [vendor["ServiceType"] for vendor in revenue_data],
            'report_date': previous_date.strftime('%Y-%m-%d')
        }

        # Render the template and send email
        html_content = render_to_string(self.template_name, context)
        plain_message = strip_tags(html_content)

        send_mail(
            subject="Revenue Report",
            message=plain_message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[
                'ayon@digitalforgood.net',
                'tangina@digitalforgood.net',
                'zakir@digitalforgood.net',
                'azmain@digitalforgood.net',
                'mafijul@digitalforgood.net',
            ],
            html_message=html_content,
            fail_silently=False
        )

        return Response({"message": "Revenue report email sent successfully!"}, status=status.HTTP_200_OK)


class RevenueReportMailAPI(APIView):
    template_name = 'report/receiver_info.html'

    def get(self, request):
        # Get today's date
        today_date = datetime.today().date()

        # Calculate previous date
        previous_date = today_date - timedelta(days=1)

        # Fetch revenue data for the previous date
        data = RevenueReport.objects.filter(date=previous_date)

        # Serialize the data
        revenue_data = RevenueReportSerializer(data, many=True).data

        context = {
            'revenue_data': revenue_data,
            "year": previous_date.year
        }

        # Render the HTML content from template
        convert_to_html_content = render_to_string(
            template_name=self.template_name,
            context=context
        )

        plain_message = strip_tags(convert_to_html_content)

        yo_send_it = send_mail(
            subject="Revenue Report",
            message=f'Vendors: {revenue_data}',
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[
                'ayon@digitalforgood.net',
                'tangina@digitalforgood.net',
                'zakir@digitalforgood.net',
                'azmain@digitalforgood.net',
                'mafijul@digitalforgood.net',
            ],
            auth_user=settings.EMAIL_HOST_USER,
            auth_password=settings.EMAIL_HOST_PASSWORD,
            html_message=convert_to_html_content,
            fail_silently=True
        )

        return Response({
            'vendors': revenue_data,
        }, status=status.HTTP_200_OK)


class ChurnMailReportAPI(APIView):
    template_name = 'report/churnInfo.html'

    def get(self, request):
        # Get today's date and previous day's date
        today_date = datetime.today().date()
        previous_date = today_date - timedelta(days=1)
        formatted_date = previous_date.strftime('%Y-%m-%d')

        # Call the stored procedure
        query = """
            CALL ChurnSummarySP(%s, %s, %s, %s)
        """
        params = [formatted_date, formatted_date, 0, 0]

        with connection.cursor() as cursor:
            cursor.execute(query, params)
            churn_data = cursor.fetchall()

        # Check if data is available
        if not churn_data:
            return Response({
                'message': 'No churn data available for the requested date.'
            }, status=status.HTTP_404_NOT_FOUND)

        # Load the email template with churn data
        context = {
            'churn_data': churn_data,
            'date': formatted_date
        }
        html_content = render_to_string(self.template_name, context)

        # Prepare plain text message
        plain_message = "Churn Report\n\n"
        for item in churn_data:
            plain_message += f"Total Churn Count: {item[0]}, Paid Churn Count: {item[1]}, " \
                             f"Unpaid Churn Count: {item[2]}, Avg Life Span: {item[3]}, " \
                             f"Avg Earning From Churned Users: {item[4]}, Portal: {item[5]}\n"

        # Send the email
        send_mail(
            subject="Churn Report - " + formatted_date,
            message=plain_message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[
                'ayon@digitalforgood.net',
                'tangina@digitalforgood.net',
                'zakir@digitalforgood.net',
                'azmain@digitalforgood.net',
                'mafijul@digitalforgood.net',
            ],  # List of recipients
            html_message=html_content,
            fail_silently=False  # You can set this to True in production to suppress errors
        )

        return Response({
            'message': 'Churn report sent successfully.',
            'churn_data': churn_data,
            'date': formatted_date
        }, status=status.HTTP_200_OK)


class RevenueAPIView(APIView):
    # authentication_classes = [JWTAuthentication]
    # permission_classes = [IsAuthenticated]

    def get(self, request):

        s_date = request.GET.get('s_date')
        e_date = request.GET.get('e_date')
        sub_type = request.GET.get('sub_type')
        portal = request.GET.get('portal')

        print(sub_type)

        if s_date and e_date:
            data = RevenueReport.objects.filter(date__gte=s_date, date__lte=e_date)
        else:
            data = RevenueReport.objects.filter(date__gte=datetime.now().date(), date__lte=datetime.now().date())
        if sub_type:
            data = data.filter(ServiceType=sub_type)
        if portal:
            if portal == '15':
                data = data.filter(ServiceType__in=['Daily', 'Tournament','Extra round purchase(Tournament)'])
            elif portal == '18':
                data = data.filter(ServiceType='Wordly')
            elif portal == 'all':
                data = data.filter(ServiceType__in=['Daily', 'Tournament', 'Wordly','Extra round purchase(Tournament)'])
            else:
                data = data.filter(portal=portal)
        revenue_data = RevenueReportSerializer(data, many=True)
        print(revenue_data)
        return Response(revenue_data.data)

    # def call_stored_procedure(self, s_date, e_date):
    #     with connection.cursor() as cursor:
    #         cursor.callproc('new_revenue_report', [s_date, e_date])
    #         # result = cursor.fetchall()
    #         return result_all_to_object(cursor)


class GrowthAPIView(APIView):
    def get(self, request):
        sdate = request.GET.get('sdate')
        edate = request.GET.get('edate')
        serviceType = request.GET.get('serviceType')
        portal = request.GET.get('portal')

        print("Received ServiceType:", serviceType)

        data = growthReport.objects.all()

        if sdate and edate:
            try:
                sdate = datetime.strptime(sdate, "%Y-%m-%d").date()
                edate = datetime.strptime(edate, "%Y-%m-%d").date()
                data = data.filter(sdate__gte=sdate, edate__lte=edate)
            except ValueError:
                return Response({"error": "Invalid date format. Use YYYY-MM-DD"}, status=400)

        if serviceType:
            data = data.filter(serviceType=serviceType)
        if portal:
            data = data.filter(portal=portal)

        gworth_data = GrowthReportSerializer(data, many=True)

        print("Serialized Data:", gworth_data.data)

        return Response(gworth_data.data)


class WinnerInsightGrowthAPIView(APIView):
    def get(self, request):

        sdate = request.GET.get('sdate')
        edate = request.GET.get('edate')
        serviceType = request.GET.get('serviceType')
        portal = request.GET.get('portal')

        print(serviceType)

        data = UpdatedWinnerInsight.objects.all()

        if sdate and edate:
            try:
                sdate = datetime.strptime(sdate, "%Y-%m-%d").date()
                edate = datetime.strptime(edate, "%Y-%m-%d").date()
                data = data.filter(sdate__gte=sdate, edate__lte=edate)
            except ValueError:
                return Response({"error": "Invalid date format. Use YYYY-MM-DD"}, status=400)

        if serviceType:
            data = data.filter(serviceType=serviceType)
        if portal:
            data = data.filter(portal=portal)

        WinnerInsight_data = UpdatedWinnerInsightSerializer(data, many=True)

        print("Serialized Data:", WinnerInsight_data.data)

        return Response(WinnerInsight_data.data)



class RevenueReportView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/revenue.html'
    context_object_name = 'revenue'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        s_date = self.request.GET.get('s_date')
        e_date = self.request.GET.get('e_date')
        portals = PORTAL_LIST
        context['portals'] = portals

        return context


class GrowthReportView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/growth.html'
    context_object_name = 'growth'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        s_date = self.request.GET.get('s_date')
        e_date = self.request.GET.get('e_date')
        portals = PORTAL_LIST
        context['portals'] = portals

        return context


class WinnerInsightGrowthReportView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/winnerInsight.html'
    context_object_name = 'growth'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        s_date = self.request.GET.get('s_date')
        e_date = self.request.GET.get('e_date')
        portals = PORTAL_LIST
        context['portals'] = portals

        return context


class WinnerUpdateView(UpdateView):
    model = Winner
    form_class = WinnerForm
    template_name = 'report/winner_update.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        followuplog = FollowupLog.objects.filter(winner=self.object)
        context['followuplog'] = followuplog
        return context

    def form_valid(self, form):
        # Save the updated Winner instance
        winner = form.save(commit=False)
        winner.save()

        # Insert data into the FollowupLog model
        followup_log = FollowupLog.objects.create(
            winner=winner,
            isPrizeGiven=winner.isPrizeGiven,
            prizeDetails=winner.prizeDetails,
            prizeGivenDate=winner.prizeGivenDate,
            message="Data updated for winner",
            status=winner.status
        )
        followup_log.save()

        return super().form_valid(form)


class SubscriptionListView(ListAPIView):
    serializer_class = SubscriptionSerializer

    def get_queryset(self):
        msisdn = self.kwargs.get('msisdn')
        queryset = Subscriptions.objects.filter(user__username=msisdn)
        return queryset


class PlayerDetailListView(TemplateView):
    template_name = 'report/subscription_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        msisdn = self.kwargs.get('msisdn')
        serviceType = self.request.GET.get('type', 'Daily')
        subscription = Subscriptions.objects.filter(user__username=msisdn, company_id=15,
                                                    serviceType=serviceType).exclude(status='INITIALIZED').last()

        if not subscription:
            subscription = Subscriptions.objects.filter(user__username=msisdn, company_id=15).exclude(status='INITIALIZED').last()
            if not subscription:
                subscription = Subscriptions.objects.filter(user__username=msisdn).exclude(status='INITIALIZED').last()
        date = datetime.today() - timedelta(days=60)
        print(subscription.SubscriptionID, msisdn, subscription.user.id)
        queryset = WebHook.objects.filter(subscriptionId=subscription.SubscriptionID, paymentId__isnull=False,
                                          timeStamp__gte=date).order_by('-timeStamp')
        context['payments'] = queryset
        context['msisdn'] = msisdn
        return context


class PlayersFinViews(LoginRequiredMixin, PermissionRequiredMixin, TemplateView):
    template_name = 'report/playerfindata.html'
    context_object_name = 'playerfin'
    permission_required = 'report.view_player_fin'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        events = Rules.objects.filter(status='active')

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        context['events'] = events

        return context


class SyncRevenueReportAPI(APIView):

    def get(self, requests):
        date = self.request.query_params.get('date')
        day = self.request.query_params.get('day')
        if not date:
            date = (datetime.now() - timedelta(days=1)).date()
        if day:
            date = get_date(day)
        data = self.call_stored_procedure(date)

        if data:
            data = data[0]
        else:
            data = {'date': date}
        #     End Else

        SuccessPayment = data.get('SuccessPayment', 0)
        OrganicSuccessPayment = data.get('OrganicSuccessPayment', 0)
        Subscription = data.get('Subscription', 0)
        Churn = data.get('Churn', 0)
        OrganicChurn = data.get('OrganicChurn', 0)
        PaidChurn = data.get('PaidChurn', 0)
        PaidSubscription = data.get('PaidSubscription', 0)
        OrganicSubscription = data.get('OrganicSubscription', 0)
        OrganicPaidSubscription = data.get('OrganicPaidSubscription', 0)
        # OrganicSuccessPayment = data.get('OrganicSuccessPayment',0)

        previous_day = get_previous_day(date)
        print(previous_day)
        opening_base = 0
        organic_base = 0
        PrevPaidBase = 0
        PrevOrganicPaidBase = 0

        prev_revenue = RevenueReport.objects.filter(date=previous_day).first()
        if prev_revenue:
            opening_base = prev_revenue.ClosingBase
            organic_base = prev_revenue.OrganicBase
            PrevPaidBase = prev_revenue.PaidBase
            PrevOrganicPaidBase = prev_revenue.OrganicPaidBase

        closing_base = opening_base + Subscription - Churn
        organicBase = organic_base + OrganicSubscription - OrganicChurn
        # PaidBase = PrevPaidBase + PaidSubscription - PaidChurn
        PaidBase = PrevPaidBase + PaidSubscription - (Churn - OrganicChurn)
        print(PaidBase, PrevPaidBase, PaidSubscription, Churn, OrganicChurn)
        OrganicPaidBase = PrevOrganicPaidBase + OrganicPaidSubscription - OrganicChurn
        UnpaidSubscription = Subscription - PaidSubscription
        UnpaidChurn = Churn - PaidChurn

        PaidBaseChange = PaidBase - PrevPaidBase

        data['RenewPayment'] = SuccessPayment - PaidSubscription
        data['OrganicRenewPayment'] = OrganicSuccessPayment - OrganicPaidSubscription
        data['OpeningBase'] = opening_base
        data['ClosingBase'] = closing_base
        data['OrganicBase'] = organicBase
        data['PaidBase'] = PaidBase
        data['OrganicPaidBase'] = OrganicPaidBase
        data['UnpaidSubscription'] = UnpaidSubscription
        data['UnpaidChurn'] = UnpaidChurn
        data['PaidBaseChange'] = PaidBaseChange

        revenueObj = RevenueReport.objects.filter(date=date).first()
        print(data)

        if revenueObj:
            serializer = RevenueReportSerializer(data=data, instance=revenueObj, many=False)
        else:
            serializer = RevenueReportSerializer(data=data, many=False)

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(data)

    def call_stored_procedure(self, s_date):
        with connection.cursor() as cursor:
            cursor.callproc('new_revenue_report', [s_date, s_date])
            print('new_revenue_report', [s_date, s_date])
            # result = cursor.fetchall()
            return result_all_to_object(cursor)


class SyncRevenueReportAPINew(APIView):

    def get(self, requests):
        date = self.request.query_params.get('date')
        day = self.request.query_params.get('day')
        if not date:
            date = (datetime.now() - timedelta(days=1)).date()
        if day:
            date = get_date(day)
        data = self.call_stored_procedure(date)

        for item in data:
            print(item)
            self.update_revenue_report(date, item)

        return Response(data)

    def update_revenue_report(self, date, data):

        ServiceType = data.get('ServiceType', 'Daily')
        portal = data.get('company', '15')
        SuccessPayment30 = data.get('SuccessPayment30', 0)
        SuccessPayment20 = data.get('SuccessPayment20', 0)
        SuccessPayment = data.get('SuccessPayment', 0)
        OrganicSuccessPayment = data.get('OrganicSuccessPayment', 0)
        Subscription = data.get('Subscription', 0)
        Churn = data.get('Churn', 0)
        PaidBase = data.get('PaidBase', 0)
        OrganicChurn = data.get('OrganicChurn', 0)
        PaidChurn = data.get('PaidChurn', 0)
        PaidSubscription = data.get('PaidSubscription', 0)
        OrganicSubscription = data.get('OrganicSubscription', 0)
        OrganicPaidSubscription = data.get('OrganicPaidSubscription', 0)
        # OrganicSuccessPayment = data.get('OrganicSuccessPayment',0)
        # Common_user = data.get('Common_user', 0)

        previous_day = get_previous_day(date)
        print(previous_day)
        opening_base = 0
        organic_base = 0
        PrevPaidBase = 0
        PrevOrganicPaidBase = 0

        prev_revenue = RevenueReport.objects.filter(date=previous_day, ServiceType=ServiceType).first()
        if prev_revenue:
            opening_base = prev_revenue.ClosingBase
            organic_base = prev_revenue.OrganicBase
            PrevPaidBase = prev_revenue.PaidBase
            PrevOrganicPaidBase = prev_revenue.OrganicPaidBase

        closing_base = opening_base + Subscription - Churn
        organicBase = organic_base + OrganicSubscription - OrganicChurn
        # PaidBase = PrevPaidBase + PaidSubscription - PaidChurn
        # PaidBase = PrevPaidBase + PaidSubscription - (Churn - OrganicChurn)
        print(PrevPaidBase, PaidSubscription, Churn, OrganicChurn)
        OrganicPaidBase = PrevOrganicPaidBase + OrganicPaidSubscription - OrganicChurn
        UnpaidSubscription = Subscription - PaidSubscription
        UnpaidChurn = Churn - PaidChurn

        PaidBaseChange = PaidBase - PrevPaidBase

        data['RenewPayment'] = SuccessPayment - PaidSubscription
        data['OrganicRenewPayment'] = OrganicSuccessPayment - OrganicPaidSubscription
        data['OpeningBase'] = opening_base
        data['ClosingBase'] = closing_base
        data['OrganicBase'] = organicBase
        data['PaidBase'] = PaidBase
        data['OrganicPaidBase'] = OrganicPaidBase
        data['UnpaidSubscription'] = UnpaidSubscription
        data['UnpaidChurn'] = UnpaidChurn
        data['PaidBaseChange'] = PaidBaseChange
        data['ServiceType'] = ServiceType
        data['portal'] = portal
        # data['SuccessPayment30'] = SuccessPayment30
        # data['ServiceType'] = ServiceType
        # data['Common_user'] = Common_user

        revenueObj = RevenueReport.objects.filter(date=date, ServiceType=ServiceType).delete()

        serializer = RevenueReportSerializer(data=data, many=False)

        serializer.is_valid(raise_exception=True)
        serializer.save()

    def call_stored_procedure(self, s_date):
        print(s_date)
        data = []
        with connection.cursor() as cursor:
            cursor.callproc('revenue_daily', [s_date, s_date])
            data = result_all_to_object(cursor)

        with connection.cursor() as cursor:
            # cursor.callproc('revenue_report_tournament', [s_date, s_date])
            cursor.callproc('revenue_tournament', [s_date, s_date])
            # result = cursor.fetchall()
            result = result_all_to_object(cursor)
            if result:
                data.append(result[0])
            else:
                data.append({'date': s_date, "ServiceType": "Tournament"})
        with connection.cursor() as cursor:
            # cursor.callproc('revenue_report_tournament', [s_date, s_date])
            cursor.callproc('revenue_wordly', [s_date, s_date])
            # result = cursor.fetchall()
            result = result_all_to_object(cursor)
            if result:
                data.append(result[0])
            else:
                data.append({'date': s_date, "ServiceType": "Wordly"})
        print(data)
        return data


class SyncUpdateAll(APIView):
    def get(self, request):
        revnue = RevenueReport.objects.all()
        for item in revnue:
            requests.get(f'http://127.0.0.1:8000/report/sync_revenue_report/?date={item.date}')

        return Response({'OK'})


class WeeklyRevenueAPIView(APIView):
    template_name = 'report/weekly_rev_mail.html'

    def get(self, request, *args, **kwargs):
        today = timezone.now().date()

        start_date_this_week = today - timedelta(days=today.weekday() + 1)
        end_date_this_week = start_date_this_week + timedelta(days=6)

        start_date_last_week = start_date_this_week - timedelta(days=7)
        end_date_last_week = start_date_last_week + timedelta(days=6)

        current_week_data = RevenueReport.objects.filter(date__range=[start_date_this_week, end_date_this_week])

        last_week_data = RevenueReport.objects.filter(date__range=[start_date_last_week, end_date_last_week])

        current_week_totals = {
            'total_subscription': current_week_data.aggregate(Sum('Subscription'))['Subscription__sum'] or 0,
            'paid_subscription': current_week_data.aggregate(Sum('PaidSubscription'))['PaidSubscription__sum'] or 0,
            'renew_payment': current_week_data.aggregate(Sum('RenewPayment'))['RenewPayment__sum'] or 0,
            'churn': current_week_data.aggregate(Sum('Churn'))['Churn__sum'] or 0,
            'paid_churn': current_week_data.aggregate(Sum('PaidChurn'))['PaidChurn__sum'] or 0,
            'failed_payment': current_week_data.aggregate(Sum('FailedPayment'))['FailedPayment__sum'] or 0,
        }

        last_week_totals = {
            'total_subscription': last_week_data.aggregate(Sum('Subscription'))['Subscription__sum'] or 0,
            'paid_subscription': last_week_data.aggregate(Sum('PaidSubscription'))['PaidSubscription__sum'] or 0,
            'renew_payment': last_week_data.aggregate(Sum('RenewPayment'))['RenewPayment__sum'] or 0,
            'churn': last_week_data.aggregate(Sum('Churn'))['Churn__sum'] or 0,
            'paid_churn': last_week_data.aggregate(Sum('PaidChurn'))['PaidChurn__sum'] or 0,
            'failed_payment': last_week_data.aggregate(Sum('FailedPayment'))['FailedPayment__sum'] or 0,
        }

        def calculate_change(current, previous):
            count_change = current - previous
            percentage_change = round((count_change / previous * 100), 0) if previous else float('inf')
            return count_change, percentage_change

        result = {
            'start_date_this_week': start_date_this_week,
            'end_date_this_week': end_date_this_week,
            'start_date_last_week': start_date_last_week,
            'end_date_last_week': end_date_last_week,
            'current_week': current_week_totals,
            'last_week': last_week_totals,
            'total_subscription_change': calculate_change(current_week_totals['total_subscription'],
                                                          last_week_totals['total_subscription']),
            'paid_subscription_change': calculate_change(current_week_totals['paid_subscription'],
                                                         last_week_totals['paid_subscription']),
            'renew_payment_change': calculate_change(current_week_totals['renew_payment'],
                                                     last_week_totals['renew_payment']),
            'churn_change': calculate_change(current_week_totals['churn'], last_week_totals['churn']),
            'paid_churn_change': calculate_change(current_week_totals['paid_churn'], last_week_totals['paid_churn']),
            'failed_payment_change': calculate_change(current_week_totals['failed_payment'],
                                                      last_week_totals['failed_payment']),
        }

        convert_to_html_content = render_to_string(
            template_name=self.template_name,
            context=result
        )

        plain_message = strip_tags(convert_to_html_content)

        send_mail(
            subject="Weekly User Report",
            message=plain_message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[
                'ayon@digitalforgood.net',
                'tangina@digitalforgood.net',
                'zakir@digitalforgood.net',
                'azmain@digitalforgood.net',
                'mafijul@digitalforgood.net',
            ],
            auth_user=settings.EMAIL_HOST_USER,
            auth_password=settings.EMAIL_HOST_PASSWORD,
            html_message=convert_to_html_content,
            fail_silently=True
        )

        return Response(result, status=status.HTTP_200_OK)


# old
# class RedeemReportView(APIView):
#     def get(self, request):
#         # Get the 'start_date' and 'end_date' from query parameters
#         start_date = request.query_params.get('start_date')
#         end_date = request.query_params.get('end_date')
#
#         # If no dates are provided, use the current date for both start_date and end_date
#         if not start_date or not end_date:
#             current_date = datetime.now().date()
#             start_date = current_date
#             end_date = current_date
#
#         try:
#             with connection.cursor() as cursor:
#                 # Call the stored procedure with the date range
#                 cursor.callproc('RedeemPointSp', [start_date, end_date])
#
#                 # Fetch all results from the stored procedure
#                 results = cursor.fetchall()
#
#                 # Structure the response data
#                 data = [
#                     {
#                         "user_id": row[0],
#                         "point": row[1],
#                         "username": row[2]
#                     }
#                     for row in results
#                 ]
#
#                 return Response(data, status=status.HTTP_200_OK)
#
#         except Exception as e:
#             return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class RedeemReportView(APIView):
    def get(self, request):
        # Get the 'start_date' and 'end_date' from query parameters
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        # If no dates are provided, use the current date for both start_date and end_date
        if not start_date or not end_date:
            current_date = datetime.now().date()
            start_date = current_date
            end_date = current_date

        try:
            with connection.cursor() as cursor:
                # Call the stored procedure with the date range
                cursor.callproc('RedeemPointSp', [start_date, end_date])

                # Fetch all results from the stored procedure
                results = cursor.fetchall()

                # Structure the response data
                data = [
                    {
                        "referee_id": row[0],
                        "referral_user_id": row[1],
                        "point": row[2],
                        "referee_username": row[3],
                        "referral_username": row[4],
                    }
                    for row in results
                ]

                return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class RedeemPointHolders(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/rp_holders.html'  # Path to your template

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        current_date = datetime.now().date()  # Get the current date
        data = []

        try:
            with connection.cursor() as cursor:
                # Call the stored procedure with the current date
                cursor.callproc('RedeemPointSp', [current_date, current_date])
                results = cursor.fetchall()

                # Structure the response data
                data = [
                    {
                        "user_id": row[0],
                        "point": row[1],
                        "username": row[2]
                    }
                    for row in results
                ]
        except Exception as e:
            print(f"Error fetching data: {str(e)}")

        context['rp'] = data  # Add the fetched data to the context
        return context


# class PrizeDisbursmentAPIView(APIView):
#
#     def get(self, request):
#
#         s_date = request.GET.get('s_date')
#         e_date = request.GET.get('e_date')
#         event_id = request.GET.get('eventId')
#
#         print(event_id)
#
#         if s_date and e_date:
#             data = PrizeDisbursment.objects.filter(date__gte=s_date, date__lte=e_date)
#         else:
#             data = PrizeDisbursment.objects.filter(date__gte=datetime.now().date(), date__lte=datetime.now().date())
#         if event_id:
#             data=data.filter(Event=event_id)
#         disbursment_data = PrizeDisbursmentSerializer(data, many=True)
#         print(disbursment_data)
#         return Response(disbursment_data.data)
#
#     def call_stored_procedure(self, s_date, e_date):
#         with connection.cursor() as cursor:
#             cursor.callproc('Disbursment', [s_date, e_date])
#             # result = cursor.fetchall()
#             return result_all_to_object(cursor)


def call_disbursment_sp(start_date, end_date, event_id):
    with connection.cursor() as cursor:
        cursor.callproc('Disbursment', [start_date, end_date, event_id])
        results = cursor.fetchall()  # Fetch all the results of the SP
    return results


def store_disbursment_data():
    # Define your event ID and date range here
    start_date = date.today() - timedelta(days=1)  # Yesterday's data
    end_date = date.today()  # Today's data
    event_id = 1  # Example event ID, adjust accordingly

    # Call the stored procedure
    sp_results = call_disbursment_sp(start_date, end_date, event_id)

    # Loop through the results and store them in the DisbursmentData model
    for result in sp_results:
        user_id, max_score, min_time, play_date, msisdn, cash_disbursment = result

        # Create and save the DisbursmentData record
        DisbursmentData.objects.create(
            user_id=user_id,
            max_score=max_score,
            min_time=min_time,
            play_date=play_date,
            msisdn=msisdn,
            cashDisbursment=cash_disbursment
        )


class CampaignReport(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/campaignRev.html'
    context_object_name = 'campaignReportRev'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        portals = PORTAL_LIST
        sDate = self.request.GET.get('sDate')
        eDate = self.request.GET.get('eDate')
        company_id = self.request.GET.get('company_id', 15)
        context['portals'] = portals

        return context


class RevenueArpuReport(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/arpuRevenue.html'
    context_object_name = 'revenueArpu'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sDate = self.request.GET.get('sDate')
        eDate = self.request.GET.get('eDate')
        portal = self.request.GET.get('portal', '0')

        portals = PORTAL_LIST
        context['portals'] = portals

        return context

class PlayerRawData(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/playerRawData.html'
    context_object_name = 'playerRawData'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        events = Rules.objects.filter(status='active', company_id__in=[15, 18], is_event=True)
        portals = Company.objects.filter(companyStatus='active')

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        context['events'] = events
        context['portals'] = portals
        return context

class DailyWinnerData(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/dailyWinnerReport.html'
    context_object_name = 'dailyWinnerData'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        events = Rules.objects.filter(status='active', company_id__in=[15, 18], is_event=True)
        portals = Company.objects.filter(companyStatus='active')

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        context['events'] = events
        context['portals'] = portals

        return context

class TopWinnerData(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/topWinnerReport.html'
    context_object_name = 'topWinnerData'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        events = Rules.objects.filter(status='active', company_id__in=[15, 18], is_event=True)
        portals = Company.objects.filter(companyStatus='active')

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        context['events'] = events
        context['portals'] = portals

        return context

class TopMemoryMatchWinnerData(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/topMemoryMatchWinnerReport.html'
    context_object_name = 'topMemoryMatchWinnerData'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        events = Rules.objects.filter(status='active', company_id__in=[15, 18], is_event=True)
        portals = Company.objects.filter(companyStatus='active')

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        difficulties = [
            {'name': 'Easy', 'value': 'easy'},
            {'name': 'Medium', 'value': 'medium'},
            {'name': 'Hard', 'value': 'hard'},
        ]
        context['events'] = events
        context['portals'] = portals
        context['difficulties'] = difficulties

        return context

class WeeklyWinnerData(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/weeklyWinnerReport.html'
    context_object_name = 'weeklyWinnerData'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        six_days_ago = (datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d')
        context['six_days_ago'] = six_days_ago

        events = Rules.objects.filter(status='active', company_id__in=[15, 18], is_event=True)
        portals = Company.objects.filter(companyStatus='active')

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        context['events'] = events
        context['portals'] = portals
        return context

class ChurnReportAPIView(APIView):
    def get(self, request, *args, **kwargs):
        # Get the start_date, end_date, and portal from query parameters
        start_date = request.query_params.get('start_date', date.today().isoformat())
        end_date = request.query_params.get('end_date', date.today().isoformat())
        portal = request.query_params.get('portal', 15)

        # Validate required inputs
        if not start_date or not end_date or not portal:
            return Response({"error": "start_date, end_date, and portal are required parameters."},
                            status=status.HTTP_400_BAD_REQUEST)

        query = """
        SELECT u.username, w.timeStamp
        FROM subscription_subscriptions AS s
        JOIN auth_user AS u ON u.id = s.user_id
        JOIN webhook_webhook AS w ON w.subscriptionId = s.SubscriptionID
        WHERE w.subscriptionStatus = 'CANCELLED' 
        AND s.company_id = %s 
        AND DATE(w.timeStamp) BETWEEN %s AND %s
        """

        try:
            with connection.cursor() as cursor:
                cursor.execute(query, (portal, start_date, end_date))
                results = cursor.fetchall()

            return Response(results, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        finally:
            connection.close()


class ChurnedUsersReportView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/churnUsers.html'
    context_object_name = 'chunedUsers'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        portals = PORTAL_LIST
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        portal = self.request.GET.get('portal')
        context['portals'] = portals

        return context


class PostbackGraphView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/postbackGraph.html'
    context_object_name = 'postbackGraph'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        vendors = Adnetwork.objects.all()
        portals = PORTAL_LIST
        context['vendors'] = vendors
        context['portals'] = portals

        # Get today's date
        today_date = datetime.today().strftime('%Y-%m-%d')

        # If no GET request, use today's date for both start and end dates
        if not self.request.GET:
            self.call_stored_procedure(context, today_date, today_date)
        else:
            sDate = self.request.GET.get('sDate', today_date)
            eDate = self.request.GET.get('eDate', today_date)
            vendorId = self.request.GET.get('vendorId', 0)
            portalId = self.request.GET.get('portalId', 0)
            self.call_stored_procedure(context, sDate, eDate, vendorId, portalId)

        return context

    def call_stored_procedure(self, context, sDate, eDate, vendorId=0, portalId=0):
        with connection.cursor() as cursor:
            # Call the stored procedure, passing the date range and other filter parameters
            cursor.callproc('PostbackSP', [sDate, eDate, vendorId, portalId])

            # Fetch the results of the stored procedure
            result = cursor.fetchall()

            # Format the results into a list of dictionaries (or a structure suitable for the frontend)
            formatted_result = [
                {
                    "vendorName": row[0],  # Assuming vendor name is in the first column
                    "impression": row[1],  # Assuming impressions are in the second column
                    "click": row[2],  # Assuming clicks are in the third column
                    "totalRevenue": row[3]  # Assuming total revenue is in the fourth column
                }
                for row in result
            ]

            # Add the formatted result to the context for use in the template
            context['stored_procedure_result'] = formatted_result


class ChurnReportNewApi(viewsets.ModelViewSet):
    serializer_class = ChurnSerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        today = datetime.today().date()
        # Fetch query parameters
        sDate = request.query_params.get('sDate', str(today))
        eDate = request.query_params.get('eDate', str(today))
        portal = request.query_params.get('portal', 0)
        vendor_id = request.query_params.get('vendor_id', 0)

        # Validate required parameters
        if not all([sDate, eDate]):
            return Response(
                {"error": "All parameters (start_date, end_date, portal, vendor_id ) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('ChurnReport', [sDate, eDate, portal, vendor_id])
                columns = [col[0] for col in cursor.description]
                result = cursor.fetchall()
                print("Stored Procedure Result:", result)

            data = []

            for row in result:
                data.append(dict(zip(columns, row)))
            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ChurnSummaryApi(viewsets.ModelViewSet):
    serializer_class = ChurnSummarySerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        today = datetime.today().date()
        # Fetch query parameters
        sDate = request.query_params.get('sDate', str(today))
        eDate = request.query_params.get('eDate', str(today))
        portal = request.query_params.get('portal', 0)
        vendor_id = request.query_params.get('vendor_id', 0)

        # Validate required parameters
        if not all([sDate, eDate]):
            return Response(
                {"error": "All parameters (start_date, end_date, portal, vendor_id ) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('ChurnSummarySP', [sDate, eDate, portal, vendor_id])
                columns = [col[0] for col in cursor.description]
                result = cursor.fetchall()
                print("Stored Procedure Result:", result)

            data = []

            for row in result:
                data.append(dict(zip(columns, row)))
            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class NewChurnReportView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/churnReport.html'
    context_object_name = 'referral'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        portals = PORTAL_LIST
        vendors = Adnetwork.objects.all()

        sDate = self.request.GET.get('sDate')
        eDate = self.request.GET.get('eDate')
        portal = self.request.GET.get('portal')
        context['portals'] = portals
        context['vendors'] = vendors

        return context


class ChurnGraphView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/churnGraph.html'
    context_object_name = 'churnGraph'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        portals = PORTAL_LIST
        sDate = self.request.GET.get('sDate')
        eDate = self.request.GET.get('eDate')
        portal = self.request.GET.get('portal')
        context['portals'] = portals

        return context


class EarningFromChurn(viewsets.ModelViewSet):
    serializer_class = EarningFromChurnSerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        today = datetime.today().date()
        # Fetch query parameters
        sDate = request.query_params.get('sDate', str(today))
        eDate = request.query_params.get('eDate', str(today))
        portal = request.query_params.get('portal', 0)

        # Validate required parameters
        if not all([sDate, eDate]):
            return Response(
                {"error": "All parameters (start_date, end_date, portal ) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('ChurnEarningSp', [sDate, eDate, portal])
                columns = [col[0] for col in cursor.description]
                result = cursor.fetchall()
                print("Stored Procedure Result:", result)

            data = []

            for row in result:
                data.append(dict(zip(columns, row)))
            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class PlayerSurveyOnChurn(viewsets.ModelViewSet):
    serializer_class = PlayerSurveyOnChurnSerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        today = datetime.today().date()
        # Fetch query parameters
        sDate = request.query_params.get('sDate', str(today))
        eDate = request.query_params.get('eDate', str(today))
        portal = request.query_params.get('portal', 0)

        # Validate required parameters
        if not all([sDate, eDate]):
            return Response(
                {"error": "All parameters (start_date, end_date, portal ) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('ChurnPlayedUserSurveySP', [sDate, eDate, portal])
                columns = [col[0] for col in cursor.description]
                result = cursor.fetchall()
                print("Stored Procedure Result:", result)

            data = []

            for row in result:
                data.append(dict(zip(columns, row)))
            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class UserActivityChurnAPI(viewsets.ModelViewSet):
    serializer_class = UserActivityOnChurnSerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        today = datetime.today().date()
        # Fetch query parameters
        sDate = request.query_params.get('sDate', str(today))
        eDate = request.query_params.get('eDate', str(today))
        portal = request.query_params.get('portal', 0)

        # Validate required parameters
        if not all([sDate, eDate]):
            return Response(
                {"error": "All parameters (start_date, end_date, portal ) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('ChurnUserActivity', [sDate, eDate, portal])
                columns = [col[0] for col in cursor.description]
                result = cursor.fetchall()
                print("Stored Procedure Result:", result)

            data = []

            for row in result:
                data.append(dict(zip(columns, row)))
            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ChurnGraphView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/churnGraph.html'
    context_object_name = 'churnGraph'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        portals = PORTAL_LIST
        sDate = self.request.GET.get('sDate')
        eDate = self.request.GET.get('eDate')
        portal = self.request.GET.get('portal')
        context['portals'] = portals

        return context


class RevenueGraphView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/revenueGraph.html'
    context_object_name = 'revenueGraph'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        portal = self.request.GET.get('portal', None)

        data = WeeklyRevenueData.objects.all()

        if portal:
            data = data.filter(portal=portal)

        context['portals'] = PORTAL_LIST
        context['data'] = data

        return context


class UserGrowthGraphView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/userGrowthGraph.html'
    context_object_name = 'userGrowthGraph'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        portal = self.request.GET.get('portal', None)

        data = growthReport.objects.all()

        if portal:
            data = data.filter(portal=portal)

        context['portals'] = PORTAL_LIST
        context['data'] = data

        return context


class WinnerInsightGraphView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/userGrowthGraph.html'
    context_object_name = 'userGrowthGraph'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        portal = self.request.GET.get('portal', None)

        data = growthReport.objects.all()

        if portal:
            data = data.filter(portal=portal)

        context['portals'] = PORTAL_LIST
        context['data'] = data

        return context


class NewPostbackAPIView(APIView):
    def get(self, request):
        sdate = request.GET.get('sdate')
        edate = request.GET.get('edate')
        portal = request.GET.get('portal', 15)
        if not sdate:
            sdate = datetime.today().strftime('%Y-%m-%d')
        if not edate:
            edate = datetime.today().strftime('%Y-%m-%d')

        with connection.cursor() as cursor:
            cursor.callproc('postbacksp_new', [sdate, edate, portal])
            results = cursor.fetchall()

            data = []
            columns = [col[0] for col in cursor.description]
            for row in results:
                data.append(dict(zip(columns, row)))

        return JsonResponse(data, safe=False)


class NewPostbackView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/newPostback.html'
    context_object_name = 'newps'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sdate = self.request.GET.get('sdate')
        edate = self.request.GET.get('edate')
        portal = self.request.GET.get('portal')

        portals = PORTAL_LIST
        context['portals'] = portals

        return context





class UserPaymentHistoryAPIView(APIView):
    def get(self, request):
        msisdn = request.GET.get('msisdn')
        data = []
        if msisdn:

            with connection.cursor() as cursor:
                cursor.callproc('PaymentHistoryByMSISDN', [msisdn])
                results = cursor.fetchall()

                data = []
                columns = [col[0] for col in cursor.description]
                for row in results:
                    data.append(dict(zip(columns, row)))

        return JsonResponse(data, safe=False)


class UserPaymentHistoryView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/user_payment_history.html'
    context_object_name = 'newps'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sdate = self.request.GET.get('sdate')
        edate = self.request.GET.get('edate')
        portal = self.request.GET.get('portal')

        portals = PORTAL_LIST
        context['portals'] = portals

        return context






class CashbackReportAPIView(APIView):
    def get(self, request):
        sdate = request.GET.get('sdate')
        edate = request.GET.get('edate')
        data = []
        if sdate and edate:

            with connection.cursor() as cursor:
                cursor.callproc('5TkCashbackOnNewSubscriptionBkash', [sdate,edate])
                results = cursor.fetchall()

                data = []
                columns = [col[0] for col in cursor.description]
                for row in results:
                    data.append(dict(zip(columns, row)))

        return JsonResponse(data, safe=False)


class CashbackReportView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/cashback_report.html'
    context_object_name = 'newps'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sdate = self.request.GET.get('sdate')
        edate = self.request.GET.get('edate')
        portal = self.request.GET.get('portal')

        portals = PORTAL_LIST
        context['portals'] = portals

        return context

class RevenueNDataReportView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/revenueNDataReport.html'
    context_object_name = 'revenueNData'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        events = Rules.objects.filter(status='active', company_id__in=[15, 18], is_event=True)
        portals = Company.objects.filter(companyStatus='active')

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        context['events'] = events
        context['portals'] = portals

        return context


class RevenueNDataReportMailAPI(APIView):
    template_name = 'report/revenue_ndata_info.html'

    def get(self, request):
        # Get today's date
        today_date = datetime.today().date()

        # Calculate previous date
        previous_date = today_date - timedelta(days=1)
        filters = {
            "date__range": (previous_date, previous_date)
        }

        dailyCharging = DailyCharging.objects.filter(**filters).values()

        if not dailyCharging:
            return JsonResponse({"message": "No records found"}, status=200)

            # convert queryset to list
        revenue_data = list(dailyCharging)

        # sum all succeed payments
        total_succeed_payment = sum(row.get("totalSuccessPayment", 0) for row in revenue_data)

        '''
        with connection.cursor() as cursor:
            cursor.callproc('get_revenue_july_report', [previous_date, previous_date])  # pass params if any
            results = cursor.fetchall()  # fetch result
            columns = [col[0] for col in cursor.description]  # column names

        # Convert to list of dicts (optional, easier for email formatting)
        revenue_data = [dict(zip(columns, row)) for row in results]
        # print(revenue_data)
        total_succeed_payment = sum(item["total_succeed_payment"] for item in revenue_data)
        '''
        context = {
            'revenue_data': revenue_data,
            "year": previous_date.year,
            "total_succeed_payment": total_succeed_payment,
        }

        # Render the HTML content from template
        convert_to_html_content = render_to_string(
            template_name=self.template_name,
            context=context
        )

        plain_message = strip_tags(convert_to_html_content)

        yo_send_it = send_mail(
            subject="Revenue Report",
            message=f'Vendors: {revenue_data}',
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[
                'ayon@digitalforgood.net',
                'tangina@digitalforgood.net',
                'zakir@digitalforgood.net',
                'azmain@digitalforgood.net',
                'mafijul@digitalforgood.net',
            ],
            auth_user=settings.EMAIL_HOST_USER,
            auth_password=settings.EMAIL_HOST_PASSWORD,
            html_message=convert_to_html_content,
            fail_silently=True
        )

        if yo_send_it:
            return Response({
                'message': 'Email sent successfully.',
                'vendors': revenue_data
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'message': 'Email sending failed.',
                'vendors': revenue_data
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class WeeklyRevenueNDataReportView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/weeklyRevenueNDataReport.html'
    context_object_name = 'weeklyRevenueNData'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        events = Rules.objects.filter(status='active', company_id__in=[15, 18], is_event=True)
        portals = Company.objects.filter(companyStatus='active')

        if not self.request.user.is_staff or not self.request.user.is_superuser:
            events = events.filter(company=self.request.user.profile.company)
        context['events'] = events
        context['portals'] = portals

        return context


class CMSNewWordlyRevenueMailAPI(APIView):
        template_name = 'report/cms-new-wordly-revenue_info.html'

        def get(self, request):
            # Get today's date
            today_date = datetime.today().date()
            # Calculate previous date
            previous_date = today_date - timedelta(days=1)
            portal_id = 18

            with connection.cursor() as cursor:
                cursor.callproc('getm_revenue_email_by_date', [previous_date, portal_id])  # pass params if any
                results = cursor.fetchall()  # fetch result
                columns = [col[0] for col in cursor.description]  # column names

            # Convert to list of dicts (optional, easier for email formatting)
            revenue_data = [dict(zip(columns, row)) for row in results]
            # print(revenue_data)

            context = {
                'revenue_data': revenue_data,
                "year": previous_date.year,
            }

            # Render the HTML content from template
            convert_to_html_content = render_to_string(
                template_name=self.template_name,
                context=context
            )

            plain_message = strip_tags(convert_to_html_content)

            yo_send_it = send_mail(
                subject="Revenue Wordly Summery Report",
                message=f'Vendors: {revenue_data}',
                # from_email=settings.EMAIL_HOST_USER,
                from_email='dev.alert08@gmail.com',
                recipient_list=[
                'ayon@digitalforgood.net',
                'tangina@digitalforgood.net',
                'zakir@digitalforgood.net',
                'azmain@digitalforgood.net',
                'mafijul@digitalforgood.net',
            ],
                # auth_user=settings.EMAIL_HOST_USER,
                auth_user="dev.alert08@gmail.com",
                auth_password=config('REPORT_MAIL_PASSWORD', default=''),
                html_message=convert_to_html_content,
                fail_silently=True
            )

            if yo_send_it:
                return Response({
                    'message': 'Email sent successfully.',
                    'vendors': revenue_data
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'message': 'Email sending failed.',
                    'vendors': revenue_data
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CMSRenewWordlyRevenueMailAPI(APIView):
    template_name = 'report/cms-renew-wordly-revenue_info.html'

    def get(self, request):
        # Get today's date
        today_date = datetime.today().date()
        # Calculate previous date
        previous_date = today_date - timedelta(days=1)
        portal_id = 18

        with connection.cursor() as cursor:
            cursor.callproc('get_renew_rev_email_by_date_portal', [previous_date, portal_id])  # pass params if any
            results = cursor.fetchall()  # fetch result
            columns = [col[0] for col in cursor.description]  # column names

        # Convert to list of dicts (optional, easier for email formatting)
        revenue_data = [dict(zip(columns, row)) for row in results]
        # print(revenue_data)

        context = {
            'revenue_data': revenue_data,
            "year": previous_date.year,
        }

        # Render the HTML content from template
        convert_to_html_content = render_to_string(
            template_name=self.template_name,
            context=context
        )

        plain_message = strip_tags(convert_to_html_content)

        yo_send_it = send_mail(
            subject="Wordly Daily Revenue & User Performance Report",
            message=f'Vendors: {revenue_data}',
            from_email=settings.EMAIL_HOST_USER,
            # from_email='dev.alert08@gmail.com',
            recipient_list=[
                'ayon@digitalforgood.net',
                'tangina@digitalforgood.net',
                'zakir@digitalforgood.net',
                'azmain@digitalforgood.net',
                'mafijul@digitalforgood.net',
            ],
            # auth_user=settings.EMAIL_HOST_USER,
            auth_user=settings.EMAIL_HOST_USER,
            auth_password=settings.EMAIL_HOST_PASSWORD,
            # auth_user="dev.alert08@gmail.com",
            # auth_password=config('REPORT_MAIL_PASSWORD', default=''),
            html_message=convert_to_html_content,
            fail_silently=True
        )

        if yo_send_it:
            return Response({
                'message': 'Email sent successfully.',
                'vendors': revenue_data
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'message': 'Email sending failed.',
                'vendors': revenue_data
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)