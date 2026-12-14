import os
import random
import time
import traceback
import calendar
from collections import defaultdict
import datetime
from datetime import timezone, date, timedelta
from dateutil import parser
from django.db import transaction
import threading

# from datetime import date, timezone
# from datetime import datetime, timedelta

import pytz
import requests
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, Q
from django.http import JsonResponse
from django.views.generic import TemplateView
from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from django.db.models import F, Window, Value, Case, When, IntegerField, Sum
from django.db.models.functions import RowNumber

from apps.subscription.models import Subscriptions
from quiz_project.authentication import ExpiringTokenAuthentication as TokenAuthentication

from apps.campaign.models import PORTAL_LIST
from apps.cms.decorators import AllowedUsersMixin
from apps.cms.models import Rules
from api.constants import get_difficulties, get_all_event_list, get_event_list, get_wordly_event_list, \
    get_winner_event_list, get_game_winner_event_list, get_wordly_winner_event, SUDOKU_EVENTS, BKASH_WORDLY_PORTAL
from apps.disbursmentReport.serializers import DailyWinnerSerializer, WeeklyWinnerSerializer, \
    DailyWinnerSummerySerializer, ReferralSerializer, FivetkWinnerSerializer, FivetkWinnerSummarySerializer, \
    TentkWinnerSummarySerializer, ReportNewlyJoinedPaidUserSerializer, NewPaidUsersForWordlySerializer, \
    ReferPointSerializer, NewDailyWinnerSerializer, WDailyWinnerSummerySerializer, ChurnBackSerializer
from apps.quizapp.models import DailyWinnerHistoryTemp, QuizPlaySummery, WeeklyWinnerHistoryTemp, UserMigrationAudit
from apps.report.models import NewlyJoinedPaidUser, ReferHistory, InsertEventDailyWinner, DailyWinnerForAllEvents, \
    DailyCharging
from apps.webhook.models import WebHook
from quiz_project.settings import BASE_DIR


# class DailyWinnerViewSet(viewsets.ModelViewSet):
#     serializer_class = DailyWinnerSerializer
#     http_method_names = ['get']
#
#     def list(self, request, *args, **kwargs):
#         # Default values
#         default_date = (date.today() - timedelta(days=1)).strftime('%Y-%m-%d')  # Yesterday's date
#
#         # Get query parameters or set defaults
#         start_date = request.query_params.get('sdate', default_date)
#         end_date = request.query_params.get('edate', start_date)  # Default to the same date as start date
#         score = request.query_params.get('score', 30)  # Default score
#         user_limit = request.query_params.get('userLimit', 30)  # Default user limit
#
#         try:
#             # Convert score and user_limit to integers
#             score = int(score)
#             user_limit = int(user_limit)
#
#             # Validate if the necessary parameters are available
#             if not start_date or not end_date or not score or not user_limit:
#                 return Response(
#                     {"error": "All parameters (sdate, edate, score, userlimit) are required."},
#                     status=status.HTTP_400_BAD_REQUEST,
#                 )
#
#             # Execute the stored procedure with the provided parameters
#             with connection.cursor() as cursor:
#                 cursor.callproc('DailyWinner', [start_date, end_date, score, user_limit])
#                 result = cursor.fetchall()
#
#             # Prepare the result for serialization
#             data = [
#                 {
#                     'msisdn': row[0],
#                     'score': row[1],
#                     'time_taken': row[2],
#                     'round_number': row[3],
#                     'date': row[4],
#                     'event_id': row[5],
#                     'paymentStatus': row[6],
#                     'payer': row[7],
#                     'amount': row[8],
#                     'serviceType': row[9],
#                     'user_rank': row[10],
#                 }
#                 for row in result
#             ]
#
#             # Serialize the data
#             serializer = self.get_serializer(data=data, many=True)
#             serializer.is_valid(raise_exception=True)
#
#             # Return the serialized data
#             return Response(serializer.data, status=status.HTTP_200_OK)
#
#         except Exception as e:
#             return Response(
#                 {"error": f"An error occurred: {str(e)}"},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             )


class DailyWinnerViewSet(viewsets.ModelViewSet):
    serializer_class = DailyWinnerSerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Fetch query parameters
        start_date = request.query_params.get('s_date')
        end_date = request.query_params.get('e_date')
        score = int(request.query_params.get('score'))
        user_limit = int(request.query_params.get('userLimit'))

        # Validate required parameters
        if not all([start_date, end_date, score, user_limit]):
            return Response(
                {"error": "All parameters (start_date, end_date, right_count, user_limit) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # Convert to integers
            score = int(score)
            user_limit = int(user_limit)
        except ValueError:
            return Response(
                {"error": "Invalid input for score or user limit. They must be integers."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # Execute the stored procedure
            with connection.cursor() as cursor:
                cursor.callproc('DailyWinner', [start_date, end_date, score, user_limit])
                result = cursor.fetchall()

            # Prepare the result for serialization
            data = [
                {
                    'msisdn': row[0],
                    'score': row[1],
                    'time_taken': row[2],
                    'round_number': row[3],
                    'date': row[4],
                    'event_id': row[5],
                    'paymentStatus': row[6],
                    'payer': row[7],
                    'amount': row[8],
                    'serviceType': row[9],
                    'user_rank': row[10],
                }
                for row in result
            ]

            # Serialize the data
            serializer = self.get_serializer(data=data, many=True)
            serializer.is_valid(raise_exception=True)

            # Return serialized data
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

class WordlyDailyWinnerViewSet(viewsets.ModelViewSet):
    serializer_class = DailyWinnerSerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Fetch query parameters
        start_date = request.query_params.get('s_date')
        end_date = request.query_params.get('e_date')
        score = request.query_params.get('score')
        user_limit = request.query_params.get('userLimit')

        # Validate required parameters
        if not all([start_date, end_date, score, user_limit]):
            return Response(
                {"error": "All parameters (s_date, e_date, score, userLimit) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # Convert to integers
            score = int(score)
            user_limit = int(user_limit)
        except ValueError:
            return Response(
                {"error": "Invalid input for score or user limit. They must be integers."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # Execute the stored procedure
            with connection.cursor() as cursor:
                cursor.callproc('WordlyWinner', [start_date, end_date, score, user_limit])
                result = cursor.fetchall()

            # Prepare the result for serialization
            data = [
                {
                    'msisdn': row[0],
                    'score': row[1],
                    'time_taken': row[2],
                    'round_number': row[3],
                    'date': row[4],
                    'event_id': row[5],
                    'paymentStatus': row[6],
                    'payer': row[7],
                    'amount': row[8],
                    'serviceType': row[9],
                    'user_rank': row[10],
                }
                for row in result
            ]

            # Serialize the data
            serializer = self.get_serializer(data=data, many=True)
            serializer.is_valid(raise_exception=True)

            # Return serialized data
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )



class WordlyDailyDisbursmentViews(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/wordlyDailytk.html'
    context_object_name = 'wordlyWinners'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        right_count = self.request.GET.get('right_count')
        user_limit = self.request.GET.get('user_limit')

        return context

class WordlyDailySumViews(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/wordlyDailyWinnerSummery.html'
    context_object_name = 'dailyWinnerSum'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')

        return context


from django.db import connection, DatabaseError


class WeeklyWinnerViewSet(viewsets.ModelViewSet):
    queryset = []  # Empty queryset to avoid the assertion error

    serializer_class = WeeklyWinnerSerializer
    http_method_names = ['get']  # Restrict to GET since this is read-only

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Extract query parameters
        start_date = request.query_params.get('s_date')
        end_date = request.query_params.get('e_date')
        event_ids = request.query_params.get('event_ids', '')  # Default to empty string if not provided
        user_limit = request.query_params.get('user_limit', 3)
        payment_count = request.query_params.get('payment_count', 3)

        # Ensure required parameters are provided
        if not all([start_date, end_date]):
            return Response({"error": "Missing required parameters: 'sdate', 'edate'."}, status=400)

        # Set event_ids to None for "all events" if it is empty or 'all'
        if event_ids == '' or event_ids == 'all' or not event_ids:
            event_ids = None

        try:
            with connection.cursor() as cursor:
                # If event_ids is None, it will fetch all events; otherwise, filter based on the provided IDs
                if event_ids:
                    cursor.execute(
                        "CALL WeeklyWinner(%s, %s, %s, %s, %s)",
                        [start_date, end_date, ','.join(event_ids.split(',')), int(user_limit), int(payment_count)]
                    )
                else:
                    events = list(Rules.objects.filter(
                        is_event=True,
                        company_id=15,
                        status='active'
                    ).exclude(event_type='Daily').values_list('id', flat=True))
                    events = ','.join(str(x) for x in events)
                    cursor.execute(
                        "CALL WeeklyWinner(%s, %s, %s, %s, %s)",  # Pass NULL for event_ids to fetch all events
                        [start_date, end_date, events, int(user_limit), int(payment_count)]
                    )
                result = cursor.fetchall()

            # Create a response with the resulting data
            columns = [
                'msisdn', 'subscription_id', 'payment_count', 'payer',
                'payment_status', 'service_type', 'total_score',
                'total_time_taken', 'user_rank'
            ]
            data = [dict(zip(columns, row)) for row in result]
            return Response(data)

        except DatabaseError as e:
            return Response({"error": f"Database error: {str(e)}"}, status=500)


class DailyWinnerReport(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/dailyWinner.html'
    context_object_name = 'dailyWinners'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        right_count = self.request.GET.get('right_count')
        user_limit = self.request.GET.get('user_limit')

        return context


class WeeklyWinnerReport(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/weeklyWinner.html'
    context_object_name = 'weeklyWinners'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get query parameters from the GET request
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        event_ids = self.request.GET.get('event_ids')
        user_limit = self.request.GET.get('user_limit', 5)  # Default to 5 if not provided
        payment_count = self.request.GET.get('payment_count', 5)  # Default to 5 if not provided

        # Filter events based on the provided logic
        events = Rules.objects.filter(
            is_event=True,
            company_id=15,
            status='active'
        ).exclude(event_type='Daily')

        # If event_ids are provided, filter further
        if event_ids:
            event_ids = event_ids.split(',')
            events = events.filter(events__in=event_ids)

        # Add the filtered events to the context
        context['events'] = events

        # Add other parameters to the context as well
        context['start_date'] = start_date
        context['end_date'] = end_date
        context['user_limit'] = user_limit
        context['payment_count'] = payment_count

        return context


class DailyWinnerSum(viewsets.ModelViewSet):
    serializer_class = DailyWinnerSummerySerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        end_date = request.query_params.get('edate')

        if not all([start_date, end_date]):
            return Response(
                {"error": "All parameters (start_date, end_date) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('UserDailyWinningSummary', [start_date, end_date])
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

class WDailyWinnerSum(viewsets.ModelViewSet):
    serializer_class = WDailyWinnerSummerySerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Fetch query parameters
        start_date = request.query_params.get('sdate')
        end_date = request.query_params.get('edate')

        # Validate required parameters
        if not all([start_date, end_date]):
            return Response(
                {"error": "All parameters (start_date, end_date) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('WordlyDailyWinSummery', [start_date, end_date])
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

class WWeeklyWinner(viewsets.ModelViewSet):
    serializer_class = WDailyWinnerSummerySerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Get today's date
        today = datetime.now().date()
        current_week_day = today.weekday()

        if current_week_day < 3:
            sdate = today - timedelta(days=(current_week_day + 4))
            edate = sdate + timedelta(days=6)
        else:
            sdate = today - timedelta(days=(current_week_day - 3))
            edate = sdate + timedelta(days=6)

        # Debug: Print calculated dates
        print(f"Calculated sdate: {sdate}")
        print(f"Calculated edate: {edate}")

        try:
            with connection.cursor() as cursor:
                cursor.callproc('WordlyWeeklyWinner', [sdate, edate])
                columns = [col[0] for col in cursor.description]
                result = cursor.fetchall()
                print("Stored Procedure Result:", result)

            data = [dict(zip(columns, row)) for row in result]
            return Response(data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

class DailyWinnerSummery(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/dailyWinnerSummery.html'
    context_object_name = 'dailyWinnerSum'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')

        return context


class PrizeReferral(viewsets.ModelViewSet):
    serializer_class = ReferralSerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Fetch query parameters
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        portal = request.query_params.get('portal')

        # Validate required parameters
        if not all([start_date, end_date]):
            return Response(
                {"error": "All parameters (start_date, end_date, portal) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('PrizeOnReferral', [start_date, end_date, portal])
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

class ReferPointAPIView(APIView):
    def get(self, request):
        # Get query parameters
        s_date = request.GET.get('s_date')
        e_date = request.GET.get('e_date')
        portal = request.GET.get('portal')

        data = ReferHistory.objects.all()

        # Filter by date range
        if s_date and e_date:
            data = data.filter(created_at__gte=s_date, created_at__lte=e_date)
        else:
            # Default to today's records if no dates are provided
            today = datetime.now().date()
            data = data.filter(created_at__gte=today, created_at__lte=today)

        # Filter by portal if provided
        if portal:
            # Assuming you add a portal field to the model
            data = data.filter(portal=portal)

        # Serialize the data
        refer_data = ReferPointSerializer(data, many=True)

        # Return the response
        return Response(refer_data.data)



class PrizeOnReferral(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/referral.html'
    context_object_name = 'referral'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        portals = PORTAL_LIST
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        portal = self.request.GET.get('portal')
        context['portals'] = portals

        return context


class FiveTkWinnerViewSet(viewsets.ModelViewSet):
    serializer_class = FivetkWinnerSerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Fetch query parameters
        sDate = request.query_params.get('sDate')
        eDate = request.query_params.get('eDate')
        scoreCap = int(request.query_params.get('scoreCap'))
        rankCap = int(request.query_params.get('rankCap'))

        # Validate required parameters
        if not all([sDate, eDate, scoreCap, rankCap]):
            return Response(
                {"error": "All parameters (sDate, eDate, scoreCap, rankCap) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # Convert to integers
            scoreCap = int(scoreCap)
            rankCap = int(rankCap)
        except ValueError:
            return Response(
                {"error": "Invalid input for scoreCap or rankCap. They must be integers."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # Execute the stored procedure
            with connection.cursor() as cursor:
                cursor.callproc('5tkWinner', [sDate, eDate, scoreCap, rankCap])
                result = cursor.fetchall()

            # Prepare the result for serialization
            data = [
                {
                    'msisdn': row[0],
                    'score': row[1],
                    'time_taken': row[2],
                    'round_number': row[3],
                    'date': row[4],
                    'event_id': row[5],
                    'paymentStatus': row[6],
                    'payer': row[7],
                    'amount': row[8],
                    'serviceType': row[9],
                    'rank': row[10],
                }
                for row in result
            ]

            # Serialize the data
            serializer = self.get_serializer(data=data, many=True)
            serializer.is_valid(raise_exception=True)

            # Return serialized data
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class FiveTkReport(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/fivetkWinner.html'
    context_object_name = 'dailyWinners'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sDate = self.request.GET.get('sDate')
        eDate = self.request.GET.get('eDate')
        scoreCap = self.request.GET.get('scoreCap')
        rankCap = self.request.GET.get('rankCap')

        return context


class FiveTkWinnerSummaryViewSet(viewsets.ModelViewSet):
    serializer_class = FivetkWinnerSummarySerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Fetch query parameters
        s_Date = request.query_params.get('s_Date')
        e_Date = request.query_params.get('e_Date')

        # Validate required parameters
        if not all([s_Date, e_Date]):
            return Response(
                {"error": "All parameters (s_Date, e_Date) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('5thWinnerSummary', [s_Date, e_Date])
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


class FiveTkReportSummary(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/fivetkWinnerSummery.html'
    context_object_name = 'fivetkWinnerSum'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sDate = self.request.GET.get('sDate')
        eDate = self.request.GET.get('eDate')

        return context


class TenTkWinnerSummaryViewSet(viewsets.ModelViewSet):
    serializer_class = TentkWinnerSummarySerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Fetch query parameters
        sDate = request.query_params.get('sDate')
        eDate = request.query_params.get('eDate')

        # Validate required parameters
        if not all([sDate, eDate]):
            return Response(
                {"error": "All parameters (sDate, eDate) are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('10tkWinner', [sDate, eDate])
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



class ChurnBackReportViewSet(viewsets.ModelViewSet):
    serializer_class = ChurnBackSerializer
    http_method_names = ['get']

    def get_queryset(self):
        return []

    def list(self, request, *args, **kwargs):
        # Fetch query parameters
        # sDate = request.query_params.get('sDate')
        # eDate = request.query_params.get('eDate')

        # Validate required parameters
        # if not all([sDate, eDate]):
        #     return Response(
        #         {"error": "All parameters (sDate, eDate) are required."},
        #         status=status.HTTP_400_BAD_REQUEST,
        #     )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('ChurnBackCashBack')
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


class TentkWinnerReport(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/tentkWinner.html'
    context_object_name = 'tentkWinner'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sDate = self.request.GET.get('sDate')
        eDate = self.request.GET.get('eDate')

        return context



class ChurnBackReport(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/churnBack.html'
    context_object_name = 'tentkWinner'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sDate = self.request.GET.get('sDate')
        eDate = self.request.GET.get('eDate')

        return context


class NewlyJoinedPaidUserAPIView(APIView):
    def get(self, request):
        # Fetch query parameters for filtering
        start_date = request.query_params.get('start_date', '2024-12-01')
        end_date = request.query_params.get('end_date', '2024-12-31')

        try:
            # Query the database
            users = NewlyJoinedPaidUser.objects.filter(
                date_joined__range=[start_date, end_date], service_type='Wordly'
            )

            # Serialize the data
            serializer = ReportNewlyJoinedPaidUserSerializer(users, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )



class NewlyJoinedPaidUserView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/newPaid.html'
    context_object_name = 'newPaid'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')

        return context


class NewPaidUsersForWordly(APIView):
    def get(self, request, *args, **kwargs):
        # Get the start_date and end_date from query parameters
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        # Validate the date format (YYYY-MM-DD)
        try:
            if start_date:
                start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            if end_date:
                end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        except ValueError:
            raise ValidationError("Date format must be YYYY-MM-DD")

        if not start_date or not end_date:
            raise ValidationError("Both start_date and end_date are required.")

        # Your custom SQL query with dynamic dates
        query = """
            SELECT u.`username`, pd.`company_id`, s.`status`, s.`payer`, s.`paymentStatus`, s.`serviceType`, pd.`created_at`,s.`createdAt`, u.`id`,s.`SubscriptionID`,w.`timeStamp`
            FROM `quizapp_participantdetail` AS pd
            JOIN `auth_user` AS u ON u.`id`=pd.`user_id`
            JOIN `subscription_subscriptions` AS s ON s.`user_id`=pd.`user_id`
            JOIN `webhook_webhook` AS w ON w.`subscriptionId`=s.`SubscriptionID`
            WHERE pd.`company_id`=18 AND DATE(pd.`created_at`) BETWEEN %s AND %s
            AND w.`dueDate` BETWEEN '2024-12-26' AND '2025-01-01' AND w.`paymentStatus`='SUCCEEDED_PAYMENT'
            AND s.`status`='SUCCEEDED' AND s.`paymentStatus`='SUCCEEDED_PAYMENT' 
            AND s.`company_id`=18 AND s.`serviceType`='Wordly' 
        """

        with connection.cursor() as cursor:
            cursor.execute(query, [start_date, end_date])
            rows = cursor.fetchall()

        # Convert the result to a list of dictionaries
        results = []
        for row in rows:
            results.append({
                'username': row[0],
                'company_id': row[1],
                'status': row[2],
                'payer': row[3],
                'paymentStatus': row[4],
                'serviceType': row[5],
                'created_at': row[6],
            })

        # Use the serializer to format the response
        serializer = NewPaidUsersForWordlySerializer(results, many=True)
        return Response(serializer.data)




class NewDailyWinnerAPIView(APIView):
    def get(self, request):
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        score = request.GET.get('score')
        user_limit = request.GET.get('user_limit')

        data = InsertEventDailyWinner.objects.all()


        if start_date and end_date:
            data = data.filter(date__gte=start_date, date__lte=end_date)
        else:
            today = datetime.now().date()
            data = data.filter(date__gte=today, date__lte=today)


        if score:
            data = data.filter(score=score)

        if user_limit:
            data = data.filter(user_limit=user_limit)

        newDailyWinner_data = NewDailyWinnerSerializer(data, many=True)

        return Response(newDailyWinner_data.data)

class CallDailyWinnerSP(APIView):

    def post(self, request, *args, **kwargs):
        return self.process_dates(request)

    def get(self, request, *args, **kwargs):
        return self.process_dates(request)

    def process_dates(self, request):
        # Get start and end date from request (query parameters or body)
        start_date_str = request.data.get('start_date', request.query_params.get('start_date', None))
        end_date_str = request.data.get('end_date', request.query_params.get('end_date', None))
        portal = request.data.get('portal', request.query_params.get('portal', None))

        if not start_date_str or not end_date_str or not portal:
            return Response(
                {"error": "start_date, end_date, and portal are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d')

            # Loop through the date range and call the stored procedure
            current_date = start_date
            while current_date <= end_date:
                sdate = current_date.strftime('%Y-%m-%d')
                edate = sdate  # Same for both start and end date

                # Call the stored procedure with the portal value
                self.call_insert_event_daily(sdate, edate, portal)

                # Move to the next day
                current_date += datetime.timedelta(days=1)

            return Response({"message": "Stored procedure called successfully."}, status=status.HTTP_200_OK)

        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def call_insert_event_daily(self, sdate, edate, portal, score=30, user_limit=30):
        try:
            # Open a cursor to interact with the database
            with connection.cursor() as cursor:
                # Call the stored procedure with the required parameters
                cursor.callproc('InsertWinnerForAllEvent', [sdate, edate, score, user_limit, portal])

            print(f"Stored procedure called for dates: {sdate} to {edate} with portal {portal}")
        except Exception as e:
            print(f"Error calling stored procedure for dates: {sdate} to {edate}. Error: {str(e)}")
            return Response(
                {"error": f"Error calling stored procedure: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class WordlyWeeklyWinnerAPIView(APIView):
    def get(self, request):
        # Get start and end dates from query parameters
        sdate = request.GET.get('sdate')
        edate = request.GET.get('edate')

        if not sdate or not edate:
            return JsonResponse({"error": "start_date and end_date are required parameters"}, status=400)

        try:
            with connection.cursor() as cursor:
                # Call the stored procedure
                cursor.callproc('WordlyWeeklyWinner', [sdate, edate])
                # Fetch all results
                results = cursor.fetchall()

                # Get column names from cursor description
                columns = [col[0] for col in cursor.description]

                # Format the results as a list of dictionaries
                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)



# class AllDailyWinnersAPIView(APIView):
#     def get(self, request):
#
#         sdate = request.GET.get('sdate')
#         edate = request.GET.get('edate')
#         serviceType = request.GET.get('serviceType')
#         # portal = request.GET.get('portal')
#
#         print(serviceType)
#
#         if sdate and edate:
#             data = DailyWinnerForAllEvents.objects.filter(date__gte=sdate, date__lte=edate)
#         else:
#             data = DailyWinnerForAllEvents.objects.filter(date__gte=datetime.now().date(), date__lte=datetime.now().date())
#         if serviceType:
#             data = data.filter(ServiceType=serviceType)
#         allWinner_data = DailyWinnerForAllEventsSerializer(data, many=True)
#         print(allWinner_data)
#         return Response(allWinner_data.data)

# start here
class AllDailyWinnersAPIView(APIView):
    def get(self, request):
        sdate = request.GET.get('sdate')
        edate = request.GET.get('edate')
        event_id = request.GET.get('event_id')

        if not sdate or not edate:
            sdate = datetime.now().date()
            edate = datetime.now().date()
        
        data = DailyWinnerForAllEvents.objects.filter(date__gte=sdate, date__lte=edate)

        if event_id and event_id != '0':
            data = data.filter(event_id=event_id)

        # Get all records
        records = data.values(
            'payer', 'event_id', 'msisdn', 'score', 'time_taken',
            'round_number', 'date', 'paymentStatus', 'amount',
            'serviceType', 'portal'
        ).annotate(
            winAmount=Sum('winAmount')
        )

        # Group by payer+event and pick best score with minimum time
        best_map = {}
        for r in records:
            key = (r['payer'], r['event_id'])
            if key not in best_map:
                best_map[key] = r
            else:
                existing = best_map[key]
                if (r['score'], -r['time_taken']) > (existing['score'], -existing['time_taken']):
                    best_map[key] = r
        
        # Now group by event_id and rank by score desc, time_taken asc
        grouped_by_event = defaultdict(list)
        for item in best_map.values():
            grouped_by_event[item['event_id']].append(item)

        result_data = []
        for event, participants in grouped_by_event.items():
            # Sort by score descending, time_taken ascending
            sorted_participants = sorted(participants, key=lambda x: (-x['score'], x['time_taken']))
            for idx, participant in enumerate(sorted_participants, start=1):
                participant['rank'] = idx
                result_data.append(participant)

        return Response(result_data)


class AllDailyWinnersView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/allDailyWinners.html'
    context_object_name = 'allDailyWinners'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sdate = self.request.GET.get('sdate')
        edate = self.request.GET.get('edate')
        # portals = PORTAL_LIST
        # context['portals'] = portals


        return context


class AllDailyWinnerSummaryAPIView(APIView):
    def get(self, request):
        sdate = request.GET.get('sdate', date.today().strftime('%Y-%m-%d'))
        edate = request.GET.get('edate', date.today().strftime('%Y-%m-%d'))
        # typeService = request.GET.get('typeService', 'Daily')
        event_id = request.GET.get('event_id', 34)        
        maxWins = request.GET.get('maxWins', 3)

        try:
            with connection.cursor() as cursor:
                cursor.callproc('AllDailyWinnerSummaryNewTest', [sdate, edate, event_id, maxWins])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class AllDailyWinnerSummaryView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/allDailyWinnerSum.html'
    context_object_name = 'allSumDaily'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')

        return context


class TournamentWinnerApi(APIView):
    def get(self, request):
        sdate = request.GET.get('sdate', date.today().strftime('%Y-%m-%d'))
        edate = request.GET.get('edate', datetime.date.today().strftime('%Y-%m-%d'))
        quizid = request.GET.get('event_id', 75)

        try:
            with connection.cursor() as cursor:
                cursor.callproc('tournamentTestSp', [sdate, edate, quizid])
                results = cursor.fetchall()


                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)




class TournamentWinnerView(LoginRequiredMixin, AllowedUsersMixin, TemplateView):
    template_name = 'report/tWinner.html'
    context_object_name = 'tWinner'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        event_id = self.request.GET.get('event_id')
        # Filter events based on the provided logic
        events = Rules.objects.filter(
            is_event=True,
            company_id=15,
            status='active'
        ).exclude(event_type='Daily')


        # Add the filtered events to the context
        context['events'] = events


        return context



# class TournamentWinnerApiFrontend(APIView):
#     def get(self, request):
#         quizid = request.GET.get('quizid')

#         if not quizid:
#             return JsonResponse({"error": "quizid parameter is required"}, status=400)

#         try:
#             with connection.cursor() as cursor:
#                 cursor.callproc('TournamentWinnersForFrontendSP', [quizid])
#                 results = cursor.fetchall()

#                 # Fetch column names from cursor description
#                 columns = [col[0] for col in cursor.description] if cursor.description else []

#                 # Convert query results to dictionary format
#                 data = [dict(zip(columns, row)) for row in results] if columns else []

#             return JsonResponse(data, safe=False)

#         except Exception as e:
#             return JsonResponse({"error": str(e)}, status=500)

class TournamentWinnerApiFrontend(APIView):
    def get(self, request):
        quizid = request.GET.get('quizid')
        numberOfWinner = request.GET.get('numberOfWinner')

        if not quizid:
            return JsonResponse({"error": "quizid parameter is required"}, status=400)
        
        if not numberOfWinner:
            numberOfWinner = 10

        try:
            with connection.cursor() as cursor:
                cursor.callproc('TournamentWinnersForFrontendTestSP', [quizid,numberOfWinner])
                results = cursor.fetchall()

                # Fetch column names from cursor description
                columns = [col[0] for col in cursor.description] if cursor.description else []

                # Convert query results to dictionary format
                data = [dict(zip(columns, row)) for row in results] if columns else []

            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        
        
class TournamentWinnerApiFrontendYesterday(APIView):
    def get(self, request):
        event_id = request.GET.get('event_id')
        # numberOfWinner = request.GET.get('startDate')
        yesterday = date.today() - timedelta(days=1)

        if not event_id:
            return JsonResponse({"error": "event_id parameter is required"}, status=400)
        

        try:
            with connection.cursor() as cursor:
                cursor.callproc('GetDailyWinnerForAllEventByDate', [event_id, yesterday])
                results = cursor.fetchall()

                # Fetch column names from cursor description
                columns = [col[0] for col in cursor.description] if cursor.description else []

                # Convert query results to dictionary format
                data = [dict(zip(columns, row)) for row in results] if columns else []

            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        

class WordlyWinnerListYesterday(APIView):
    def get(self, request):
        yesterday = date.today() - timedelta(days=1)        

        try:
            with connection.cursor() as cursor:
                cursor.callproc('GetDailyWinnerForWordlyByDate', [yesterday])
                results = cursor.fetchall()

                # Fetch column names from cursor description
                columns = [col[0] for col in cursor.description] if cursor.description else []

                # Convert query results to dictionary format
                data = [dict(zip(columns, row)) for row in results] if columns else []

            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        
    
class MemoryMatchWinnerYesterday(APIView):
    def get(self, request):
        difficulty = request.GET.get('difficulty')
        # numberOfWinner = request.GET.get('startDate')
        yesterday = date.today() - timedelta(days=1)

        if not difficulty:
            return JsonResponse({"error": "difficulty parameter is required"}, status=400)
        

        try:
            with connection.cursor() as cursor:
                cursor.callproc('GetDailyWinnerForMemoryMatchByDate', [yesterday,difficulty])
                results = cursor.fetchall()

                # Fetch column names from cursor description
                columns = [col[0] for col in cursor.description] if cursor.description else []

                # Convert query results to dictionary format
                data = [dict(zip(columns, row)) for row in results] if columns else []

            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

class TournamentWinnerUserApiFrontend(APIView):
    def get(self, request):
        quizid = request.GET.get('quizid')
        msisdn = request.GET.get('msisdn')

        if not quizid:
            return JsonResponse({"error": "quizid parameter is required"}, status=400)
        if not msisdn:
            return JsonResponse({"error": "msisdn parameter is required"}, status=400)

        try:
            with connection.cursor() as cursor:
                cursor.callproc('TournamentWinnerForUserSP', [quizid, msisdn])
                results = cursor.fetchall()

                # Fetch column names from cursor description
                columns = [col[0] for col in cursor.description] if cursor.description else []

                # Convert query results to dictionary format
                data = [dict(zip(columns, row)) for row in results] if columns else []

            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class TWinnersWithQuizidandMsisdn(APIView):
    def get(self, request):
        quizid = request.GET.get('quizid')
        msisdn = request.GET.get('msisdn')

        if not quizid:
            return JsonResponse({"error": "quizid parameter is required"}, status=400)

        try:
            with connection.cursor() as cursor:
                if msisdn:
                    cursor.callproc('TWinnersWithQuizidandMsisdnSP', [quizid, msisdn])
                else:
                    cursor.callproc('TWinnersWithQuizidandMsisdnSP', [quizid, None])

                results = cursor.fetchall()

                # Fetch column names from cursor description
                columns = [col[0] for col in cursor.description] if cursor.description else []

                # Convert query results to dictionary format
                data = [dict(zip(columns, row)) for row in results] if columns else []

            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class WordlyWeeklyNWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")
        try:
            with connection.cursor() as cursor:
                cursor.callproc('weekly_wordly_winner_july_service_type', [start_date, end_date])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)

class WeeklyWinnerAPIView(APIView):
    # authentication_classes = (TokenAuthentication,)
    # permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        event_id = request.GET.get('event_id', 0)
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")
        try:
            with connection.cursor() as cursor:
                cursor.callproc('weekly_daily_winner_july_by_event', [event_id, start_date, end_date])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = []
                for row in results:
                    row_dict = dict(zip(columns, row))
                    if "1798533533" in str(row_dict.values()):
                        continue
                    data.append(row_dict)

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)

class ProcessDailyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        event_list = [34, 75, 149, 150]  # You can expand this list
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")

        current_date = start_date
        all_data = []

        try:
            while current_date <= end_date:
                date_str = current_date.strftime('%Y-%m-%d')

                for event_id in event_list:
                    try:
                        with connection.cursor() as cursor:
                            cursor.callproc('GetDailyWinnerForAllEventByDate', [event_id, date_str])
                            results = cursor.fetchall()

                            columns = [col[0] for col in cursor.description] if cursor.description else []
                            records = [dict(zip(columns, row)) for row in results] if columns else []

                            # Optional: process or transform records here
                            all_data.extend(records)

                            # Bulk create to improve performance
                            objs = [
                                DailyWinnerHistoryTemp(
                                    msisdn=item.get('msisdn'),
                                    time_taken=item.get('time_taken'),
                                    right_count=item.get('right_count'),
                                    category=item.get('category'),
                                    event_id=item.get('event_id'),
                                    portal_id=item.get('portal_id'),
                                    serial_no=item.get('global_rank'),
                                    service_type=item.get('serviceType'),
                                    user_id=item.get('user_id'),
                                    date=item.get('date'),
                                    payer=item.get('payer'),
                                    subscription_id=item.get('subscription_id'),
                                    webhook_id=item.get('webhook_id')
                                )
                                for item in records
                            ]
                            if objs:
                                DailyWinnerHistoryTemp.objects.bulk_create(objs)

                    except Exception as e_event:
                        print(f"Error processing event {event_id} on {date_str}: {e_event}")
                        continue  # skip this event and continue loop

                current_date += timedelta(days=1)

            return Response(all_data, status=200)

        except Exception as e:
            return Response({"error": str(e)}, status=500)

class ProcessWordlyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")
        current_date = start_date
        all_data = []

        try:
            while current_date <= end_date:
                date_str = current_date.strftime('%Y-%m-%d')

                with connection.cursor() as cursor:
                    cursor.callproc('GetDailyWinnerForWordlyByDate', [date_str])
                    results = cursor.fetchall()
                    columns = [col[0] for col in cursor.description] if cursor.description else []
                    records = [dict(zip(columns, row)) for row in results] if columns else []

                    all_data.extend(records)

                    # Bulk insert for efficiency
                    objs = [
                        DailyWinnerHistoryTemp(
                            msisdn=item.get('msisdn'),
                            time_taken=item.get('time_taken'),
                            right_count=item.get('right_count'),
                            category=item.get('category'),
                            event_id=item.get('event_id'),
                            portal_id=item.get('portal_id'),
                            serial_no=item.get('global_rank'),
                            service_type=item.get('serviceType'),
                            user_id=item.get('user_id'),
                            date=item.get('date'),
                            payer=item.get('payer'),
                            subscription_id=item.get('subscription_id'),
                            webhook_id=item.get('webhook_id')
                        )
                        for item in records
                    ]
                    if objs:
                        DailyWinnerHistoryTemp.objects.bulk_create(objs)

                current_date += timedelta(days=1)

            return JsonResponse(all_data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

class ProcessCronDailyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        event_list = [34, 75, 149, 150, 134]
        yesterday = date.today() - timedelta(days=1)
        all_data = []
        summary = []  # per-event info

        try:
            with connection.cursor() as cursor:
                for event_id in event_list:
                    try:
                        cursor.callproc('GetDailyWinnerForAllEventByDate', [event_id, yesterday])
                        results = cursor.fetchall()
                        columns = [col[0] for col in cursor.description] if cursor.description else []
                        records = [dict(zip(columns, row)) for row in results] if columns else []

                        # Drain extra result sets to prevent "commands out of sync"
                        while cursor.nextset():
                            cursor.fetchall()

                        all_data.extend(records)

                        # Bulk insert only if record doesn't exist
                        objs = []
                        for item in records:
                            exists = DailyWinnerHistoryTemp.objects.filter(
                                msisdn=item.get('msisdn'),
                                event_id=item.get('event_id'),
                                date=item.get('date')
                            ).exists()
                            if not exists:
                                objs.append(
                                    DailyWinnerHistoryTemp(
                                        msisdn=item.get('msisdn'),
                                        time_taken=item.get('time_taken'),
                                        right_count=item.get('right_count'),
                                        category=item.get('category'),
                                        event_id=item.get('event_id'),
                                        portal_id=item.get('portal_id'),
                                        serial_no=item.get('global_rank'),
                                        service_type=item.get('serviceType'),
                                        user_id=item.get('user_id'),
                                        date=item.get('date'),
                                        payer=item.get('payer'),
                                        subscription_id=item.get('subscription_id'),
                                        webhook_id=item.get('webhook_id')
                                    )
                                )

                        inserted = 0
                        if objs:
                            DailyWinnerHistoryTemp.objects.bulk_create(objs)
                            inserted = len(objs)

                        summary.append({
                            "event_id": event_id,
                            "fetched": len(records),
                            "inserted": inserted,
                        })

                    except Exception as e_event:
                        print(f"❌ Error processing event {event_id}: {e_event}")
                        summary.append({
                            "event_id": event_id,
                            "error": str(e_event)
                        })
                        continue  # skip to next event

            return JsonResponse({
                "success": True,
                "date": str(yesterday),
                "message": "Daily Data processed successfully",
                "summary": summary,
                "total_records": len(all_data),
            }, status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class ProcessCronWordlyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        yesterday = date.today() - timedelta(days=1)
        all_data = []

        try:
            with connection.cursor() as cursor:
                cursor.callproc('GetDailyWinnerForWordlyByDate', [yesterday])

                # Fetch the first result set
                results = cursor.fetchall()
                columns = [col[0] for col in cursor.description] if cursor.description else []
                records = [dict(zip(columns, row)) for row in results] if columns else []

                # Drain any extra result sets to avoid "commands out of sync"
                while cursor.nextset():
                    cursor.fetchall()

                inserted = 0
                objs = []

                for item in records:
                    # Check if record already exists
                    exists = DailyWinnerHistoryTemp.objects.filter(
                        msisdn=item.get('msisdn'),
                        event_id=item.get('event_id'),
                        date=item.get('date')
                    ).exists()

                    if not exists:
                        objs.append(
                            DailyWinnerHistoryTemp(
                                msisdn=item.get('msisdn'),
                                time_taken=item.get('time_taken'),
                                right_count=item.get('right_count'),
                                category=item.get('category'),
                                event_id=item.get('event_id'),
                                portal_id=item.get('portal_id'),
                                serial_no=item.get('global_rank'),
                                service_type=item.get('serviceType'),
                                user_id=item.get('user_id'),
                                date=item.get('date'),
                                payer=item.get('payer'),
                                subscription_id=item.get('subscription_id'),
                                webhook_id=item.get('webhook_id')
                            )
                        )

                if objs:
                    DailyWinnerHistoryTemp.objects.bulk_create(objs)
                    inserted = len(objs)

                all_data.extend(records)

            return JsonResponse({
                "success": True,
                "date": str(yesterday),
                "fetched": len(records),
                "inserted": inserted
            }, status=200)

        except Exception as e:
            return JsonResponse({
                "success": False,
                "error": str(e)
            }, status=500)


class ProcessCronMemoryMatchWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        yesterday = date.today() - timedelta(days=1)
        difficulties = ['easy', 'medium', 'hard']
        all_data = []
        summary = []

        try:
            for difficulty in difficulties:
                try:
                    with connection.cursor() as cursor:
                        cursor.callproc('GetDailyWinnerForMemoryMatchByDate', [yesterday, difficulty])
                        results = cursor.fetchall()
                        columns = [col[0] for col in cursor.description] if cursor.description else []
                        records = [dict(zip(columns, row)) for row in results] if columns else []

                        # Drain extra result sets
                        while cursor.nextset():
                            cursor.fetchall()

                        all_data.extend(records)

                        # ORM objects for bulk insert (skip if record exists)
                        objs = []
                        for item in records:
                            exists = DailyWinnerHistoryTemp.objects.filter(
                                msisdn=item.get('msisdn'),
                                event_id=item.get('event_id'),
                                category=item.get('category'),
                                date=item.get('date')
                            ).exists()
                            if not exists:
                                objs.append(
                                    DailyWinnerHistoryTemp(
                                        msisdn=item.get('msisdn'),
                                        time_taken=item.get('time_taken'),
                                        right_count=item.get('right_count'),
                                        category=item.get('category'),
                                        event_id=item.get('event_id'),
                                        portal_id=item.get('portal_id'),
                                        serial_no=item.get('global_rank'),
                                        service_type=item.get('serviceType'),
                                        user_id=item.get('user_id'),
                                        date=item.get('date'),
                                        payer=item.get('payer'),
                                        subscription_id=item.get('subscription_id'),
                                        webhook_id=item.get('webhook_id')
                                    )
                                )

                        inserted = 0
                        if objs:
                            DailyWinnerHistoryTemp.objects.bulk_create(objs)
                            inserted = len(objs)

                        summary.append({
                            "difficulty": difficulty,
                            "fetched": len(records),
                            "inserted": inserted,
                        })

                except Exception as e_diff:
                    summary.append({
                        "difficulty": difficulty,
                        "error": str(e_diff)
                    })
                    continue  # skip this difficulty and move on

            return JsonResponse({
                "success": True,
                "date": str(yesterday),
                "summary": summary,
                "total_fetched": len(all_data)
            }, status=200)

        except Exception as e:
            return JsonResponse({
                "success": False,
                "error": str(e)
            }, status=500)


class ProcessCronGameWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        yesterday = date.today() - timedelta(days=1)
        # sudoku game
        event_list = [152, 153, 154, 155]
        all_data = []
        summary = []

        try:
            for event_id in event_list:
                try:
                    with connection.cursor() as cursor:
                        cursor.callproc('GetDailyWinnerForGameByDate', [yesterday, event_id])
                        results = cursor.fetchall()
                        columns = [col[0] for col in cursor.description] if cursor.description else []
                        records = [dict(zip(columns, row)) for row in results] if columns else []

                        # Drain extra result sets
                        while cursor.nextset():
                            cursor.fetchall()

                        all_data.extend(records)

                        # ORM objects for bulk insert (skip if record exists)
                        objs = []
                        for item in records:
                            exists = DailyWinnerHistoryTemp.objects.filter(
                                msisdn=item.get('msisdn'),
                                event_id=item.get('event_id'),
                                category=item.get('category'),
                                date=item.get('date')
                            ).exists()
                            if not exists:
                                objs.append(
                                    DailyWinnerHistoryTemp(
                                        msisdn=item.get('msisdn'),
                                        time_taken=item.get('time_taken'),
                                        right_count=item.get('right_count'),
                                        category=item.get('category'),
                                        event_id=item.get('event_id'),
                                        portal_id=item.get('portal_id'),
                                        serial_no=item.get('global_rank'),
                                        service_type=item.get('serviceType'),
                                        user_id=item.get('user_id'),
                                        date=item.get('date'),
                                        payer=item.get('payer'),
                                        subscription_id=item.get('subscription_id'),
                                        webhook_id=item.get('webhook_id')
                                    )
                                )

                        inserted = 0
                        if objs:
                            DailyWinnerHistoryTemp.objects.bulk_create(objs)
                            inserted = len(objs)

                        summary.append({
                            "event_id": event_id,
                            "fetched": len(records),
                            "inserted": inserted,
                        })

                except Exception as e_diff:
                    summary.append({
                        "event_id": event_id,
                        "error": str(e_diff)
                    })
                    continue  # skip this difficulty and move on

            return JsonResponse({
                "success": True,
                "date": str(yesterday),
                "summary": summary,
                "total_fetched": len(all_data)
            }, status=200)

        except Exception as e:
            return JsonResponse({
                "success": False,
                "error": str(e)
            }, status=500)


class ProcessMemoryMatchWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        difficulties = ['easy', 'medium', 'hard']
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")
        current_date = start_date
        all_data = []

        try:
            while current_date <= end_date:
                yesterday_str = current_date.strftime('%Y-%m-%d')

                for difficulty in difficulties:
                    with connection.cursor() as cursor:
                        cursor.callproc('GetDailyWinnerForMemoryMatchByDate', [yesterday_str, difficulty])
                        results = cursor.fetchall()

                        columns = [col[0] for col in cursor.description] if cursor.description else []
                        records = [dict(zip(columns, row)) for row in results] if columns else []

                        all_data.extend(records)

                        # Bulk insert for this batch
                        objs = [
                            DailyWinnerHistoryTemp(
                                msisdn=item.get('msisdn'),
                                time_taken=item.get('time_taken'),
                                right_count=item.get('right_count'),
                                category=item.get('category'),
                                event_id=item.get('event_id'),
                                portal_id=item.get('portal_id'),
                                serial_no=item.get('global_rank'),
                                service_type=item.get('serviceType'),
                                user_id=item.get('user_id'),
                                date=item.get('date'),
                                payer=item.get('payer'),
                                subscription_id=item.get('subscription_id'),
                                webhook_id=item.get('webhook_id')
                            )
                            for item in records
                        ]
                        if objs:
                            DailyWinnerHistoryTemp.objects.bulk_create(objs)

                current_date += timedelta(days=1)
                print(f"Processed date: {current_date}")

            return JsonResponse(all_data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class ProcessWeeklyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")
        event_id = request.GET.get('event_id', 0)
        try:
            with connection.cursor() as cursor:
                cursor.callproc('process_quizard_weekly_winner_by_date_range_july', [event_id, start_date, end_date])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class ProcessWeeklyWordlyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        # event_id = request.GET.get('event_id', 0)
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")
        try:
            with connection.cursor() as cursor:
                cursor.callproc('process_wordly_weekly_winner_by_date_range', [start_date, end_date])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)

class ProcessWeeklyMemoryMatchyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        event_id = request.GET.get('event_id', 0)
        difficulty = request.GET.get('difficulty')
        # difficulty = 'hard'
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")
        try:
            with connection.cursor() as cursor:
                cursor.callproc('process_memory_match_weekly_winner_july_by_date_range', [event_id, difficulty, start_date, end_date])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)

class ProcessOldCronUnpaidDailyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        event_list = [34, 75, 149, 150, 67, 79, 134, 151]
        yesterday = date.today() - timedelta(days=1)
        summary = []

        for event_id in event_list:
            try:
                with connection.cursor() as cursor:
                    cursor.callproc('process_unpaid_info_july_by_event_id', [event_id, yesterday])
                    results = cursor.fetchall()
                    columns = [col[0] for col in cursor.description] if cursor.description else []
                    data = [dict(zip(columns, row)) for row in results] if columns else []

                    while cursor.nextset():
                        cursor.fetchall()

                result_counts = getOffPaymentInfoAndStoreWebhook(data)

                summary.append({
                    "event_id": event_id,
                    "fetched": len(data),
                    "saved": result_counts.get("saved", 0),
                    "skipped": result_counts.get("skipped", 0)
                })

            except Exception as e_event:
                traceback.print_exc()
                summary.append({
                    "event_id": event_id,
                    "error": str(e_event)
                })

        return JsonResponse({
            "success": True,
            "message": "Unpaid Data processed successfully",
            "summary": summary,
            "total_records": sum(item.get("fetched", 0) for item in summary)
        }, status=200)

class ProcessCronOffUnpaidDailyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        yesterday = date.today() - timedelta(days=1)
        summary = []

        try:
            event_fetched = 0
            saved_count = 0
            skipped_count = 0

            # Call stored procedure
            with connection.cursor() as cursor:
                cursor.callproc('process_unpaid_info_july_by_date', [yesterday])
                results = cursor.fetchall()
                columns = [col[0] for col in cursor.description] if cursor.description else []
                data = [dict(zip(columns, row)) for row in results] if columns else []

                # Drain any remaining result sets
                while cursor.nextset():
                    cursor.fetchall()

            event_fetched = len(data)

            # Process records safely
            try:
                result_counts = self.getPaymentInfoAndStoreWebhook(data)
                saved_count = result_counts.get("saved", 0)
                skipped_count = result_counts.get("skipped", 0)
            except Exception as e_webhook:
                traceback.print_exc()
                skipped_count = len(data)
                print(f"Error processing webhooks: {e_webhook}")

            summary.append({
                "fetched": event_fetched,
                "saved": saved_count,
                "skipped": skipped_count
            })

            print(f"✅ fetched={event_fetched}, saved={saved_count}, skipped={skipped_count}")

            return JsonResponse({
                "success": True,
                "message": "Unpaid Data processed successfully",
                "summary": summary,
                "total_records": len(data)
            }, status=200)

        except Exception as e:
            traceback.print_exc()
            return JsonResponse({
                "success": False,
                "error": "Internal Server Error",
                "details": str(e)
            }, status=500)

class ProcessCronUnpaidDailyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        yesterday = date.today() - timedelta(days=1)
        summary = []

        try:
            event_fetched = 0
            total_saved = 0
            total_skipped = 0

            # Call stored procedure
            with connection.cursor() as cursor:
                cursor.callproc('process_unpaid_info_july_by_date', [yesterday])
                # cursor.callproc('process_unpaid_info_july_by_event_id', [151, yesterday])

                results = cursor.fetchall()
                columns = [col[0] for col in cursor.description] if cursor.description else []
                data = [dict(zip(columns, row)) for row in results] if columns else []

                # Drain any remaining result sets
                while cursor.nextset():
                    cursor.fetchall()

            event_fetched = len(data)

            # Process in batches of 5
            batch_size = 5
            for i in range(0, len(data), batch_size):
                batch = data[i:i+batch_size]

                try:
                    result_counts = self.getPaymentInfoAndStoreWebhook(batch)
                    saved_count = result_counts.get("saved", 0)
                    skipped_count = result_counts.get("skipped", 0)
                except Exception as e_webhook:
                    traceback.print_exc()
                    saved_count = 0
                    skipped_count = len(batch)
                    print(f"Error processing batch {i // batch_size + 1}: {e_webhook}")

                total_saved += saved_count
                total_skipped += skipped_count

                summary.append({
                    "batch_number": (i // batch_size) + 1,
                    "processed": len(batch),
                    "saved": saved_count,
                    "skipped": skipped_count
                })

                print(f"Batch {(i // batch_size) + 1}: processed={len(batch)}, saved={saved_count}, skipped={skipped_count}")

            return JsonResponse({
                "success": True,
                "message": "Unpaid Data processed successfully",
                "summary": summary,
                "total_records": len(data),
                "total_saved": total_saved,
                "total_skipped": total_skipped
            }, status=200)

        except Exception as e:
            traceback.print_exc()
            return JsonResponse({
                "success": False,
                "error": "Internal Server Error",
                "details": str(e)
            }, status=500)


    def safe_bulk_insert(self, objs, *, batch_size=1000, retries=3, delay=3):
        """
        Safe bulk insert with retries and duplicate check by trxId.
        """
        if not objs:
            return

        # ✅ Step 1: collect trxIds from objs
        trx_ids = [o.trxId for o in objs if o.trxId]

        if trx_ids:
            # ✅ Step 2: find which trxIds already exist
            existing_trxids = set(
                WebHook.objects.filter(trxId__in=trx_ids).values_list("trxId", flat=True)
            )
        else:
            existing_trxids = set()

        # ✅ Step 3: filter out duplicates
        new_objs = [o for o in objs if o.trxId not in existing_trxids]

        if not new_objs:
            print("ℹ️ No new webhooks to insert (all trxIds exist).")
            return

        # ✅ Step 4: try bulk insert with retries
        for attempt in range(1, retries + 1):
            try:
                with transaction.atomic():
                    WebHook.objects.bulk_create(new_objs, batch_size=batch_size)
                print(f"✅ Bulk insert success, {len(new_objs)} new records saved.")
                return
            except DatabaseError as e:
                if "Lock wait timeout" in str(e) or "deadlock" in str(e).lower():
                    print(f"⚠️ DB lock issue (attempt {attempt}/{retries}), retrying in {delay}s...")
                    time.sleep(delay)
                    continue
                else:
                    print(f"❌ Bulk insert failed permanently: {e}")
                    raise

        print("❌ Max retries reached, bulk insert failed.")

    def getPaymentInfoAndStoreWebhook(self, data):
           # now = datetime.datetime.now(datetime.timezone.utc)
           # eight_days_ago = now - datetime.timedelta(days=8)
            now = datetime.date.today()
            timestamp_now = datetime.datetime.now()

            # Get 8 days ago (just date, no time)
            eight_days_ago = now - datetime.timedelta(days=8)

            webhook_objs = []
            saved_count = 0
            skipped_count = 0
            for item in data:
                    msisdn = item.get('msisdn')
                    subscriptionID = item.get('subscriptionID')
                    subscriptionRequestId = item.get('subscriptionRequestId')
                    serviceType = item.get('serviceType')

                    if not subscriptionRequestId:
                        skipped_count += 1
                        continue

                    # Fetch subscription safely
                    try:
                        sqdata =  subscription_query(msisdn, serviceType ,subscriptionRequestId)
                        print("subscription info-------------start")
                        print(sqdata)
                        if sqdata.get('status') == 'NOT_FOUND':
                            skipped_count += 1
                            continue
                        prevSubscriptionId = subscriptionID
                        subscriptionID = sqdata.get('id')
                        print(f"{prevSubscriptionId} ---- new --- {subscriptionID}")

                        if not subscriptionID or subscriptionID <= 0:
                            skipped_count += 1
                            continue
                        #  'lastSuccessfulPaymentDate': '2025-08-14 15:16:15'
                        lastSuccessfulPaymentDateTimeStr = sqdata.get('lastSuccessfulPaymentDate')
                        if lastSuccessfulPaymentDateTimeStr:
                            lastSuccessfulPaymentDate = datetime.datetime.strptime( lastSuccessfulPaymentDateTimeStr, "%Y-%m-%d %H:%M:%S" ).date()
                            if not (eight_days_ago <= lastSuccessfulPaymentDate <= now):
                                print(f"{eight_days_ago} ---- lastSuccessfulPaymentDate --- {lastSuccessfulPaymentDate}")
                                skipped_count += 1
                                continue
                        else:
                            print("No valid lastSuccessfulPaymentDateTime string provided")
                            continue

                    except Exception as e:
                        print(f"Error fetching subscription request id for {msisdn}: {e}")
                        skipped_count += 1
                        continue
                    '''
                    try:
                        sdata = get_subscription_by_id(msisdn, subscriptionID)
                        if sdata.get('status') == 'NOT_FOUND':
                            skipped_count += 1
                            continue
                    except Exception as e:
                        print(f"Error fetching subscription for {msisdn}: {e}")
                        skipped_count += 1
                        continue
                    '''
                    # Fetch payment safely


                    try:
                        paymentVerify = get_payment_list_by_subscription_id(msisdn, serviceType, subscriptionID)
                        # print("payment collect info-------------start")
                        # print(paymentVerify[-1])
                    except Exception:
                        skipped_count += 1
                        continue

                    if not paymentVerify or paymentVerify[-1].get('status') != 'SUCCEEDED_PAYMENT':
                        skipped_count += 1
                        continue

                    last_payment = paymentVerify[-1]
                    print(last_payment)
                    # Parse dates safely
                    try:
                        dueDate_str = last_payment.get('dueDate')
                        trxTime_str = last_payment.get('trxTime')

                        # dueDate_datetime = parser.isoparse(dueDate_str).replace(tzinfo=datetime.timezone.utc)
                        dueDate_date = datetime.date.fromisoformat(dueDate_str)
                       # dueDate_datetime = datetime.fromisoformat(dueDate_str.replace("Z", "+00:00"))
                       #  trxTime_obj = parser.isoparse(trxTime_str).replace(tzinfo=datetime.timezone.utc) if trxTime_str else None
                        trxTime_obj = datetime.datetime.fromisoformat(trxTime_str).replace(tzinfo=None) if trxTime_str else None

                        if not (eight_days_ago <= dueDate_date <= now):
                            skipped_count += 1
                            print(f"{dueDate_date} ---- saved procceed --- {subscriptionID}")
                            continue
                    except Exception as e:
                        skipped_count += 1
                        continue

                    # Append webhook object

                    webhook_objs.append(
                        WebHook(
                            subscriptionId=subscriptionID,
                            dueDate= dueDate_date,
                            paymentStatus=last_payment.get('status'),
                            amount=last_payment.get('amount', 0),
                            trxId=last_payment.get('trxId', ''),
                            trxDate=trxTime_obj,
                            payer=sqdata.get('payer', ''),
                            subscriptionRequestId=subscriptionRequestId,
                            subscriptionStatus=sqdata.get('status', ''),
                            paymentId=last_payment.get('id', ''),
                            timeStamp=timestamp_now,
                            isVerified=True
                        )
                    )
                    saved_count += 1

            # Bulk insert safely

            if webhook_objs:
                 self.safe_bulk_insert(webhook_objs, batch_size=500, retries=3, delay=3)
            '''
            if webhook_objs:
                try:
                    with transaction.atomic():
                        # WebHook.objects.bulk_create(webhook_objs)
                        WebHook.objects.bulk_create(webhook_objs, batch_size=1000)
                except Exception as e_db:
                    print(f"Error saving webhooks to DB: {e_db}")
            '''
            print(f"{saved_count} webhooks saved, {skipped_count} skipped.")
            return {"saved": saved_count, "skipped": skipped_count}


class ProcessUnpaidDailyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        event_list = [34, 75, 149, 150, 67, 79, 151]
        yesterday = date.today() - timedelta(days=1)

        try:
            # Use a single cursor for all events (more efficient)
            with connection.cursor() as cursor:
                for event_id in event_list:
                    try:
                        cursor.callproc('process_unpaid_info_july_by_event_id', [event_id, yesterday])
                        results = cursor.fetchall()

                        # Get column names
                        columns = [col[0] for col in cursor.description] if cursor.description else []

                        # Convert results to dict
                        data = [dict(zip(columns, row)) for row in results] if columns else []

                        # Process the data
                        getOffPaymentInfoAndStoreWebhook(data)


                    except Exception as e_event:
                        # Handle per-event exception, continue loop
                        print(f"Error processing event {event_id}: {e_event}")
                        continue

            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

class ProcessUnpaidWordlyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        yesterday = date.today() - timedelta(days=1)
        now = datetime.datetime.now(datetime.timezone.utc)
        eight_days_ago = now - timedelta(days=8)
        try:
            with connection.cursor() as cursor:
                cursor.callproc('process_unpaid_info_july_wordly', [yesterday])
                results = cursor.fetchall()

                # Fetch column names from cursor description
                columns = [col[0] for col in cursor.description] if cursor.description else []

                # Convert query results to dictionary format
                data = [dict(zip(columns, row)) for row in results] if columns else []
                getTTPaymentInfoAndStoreWebhook(data)
                return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

def getTTPaymentInfoAndStoreWebhook(data):
    now = datetime.datetime.now(datetime.timezone.utc)
    eight_days_ago = now - timedelta(days=8)
    webhook_objs = []
    saved_count = 0
    skipped_count = 0

    for item in data:
        msisdn = item.get('msisdn')
        subscriptionID = item.get('subscriptionID')

        if not subscriptionID or subscriptionID <= 0:
            skipped_count += 1
            continue

        # Safe subscription fetch
        try:
            sdata = get_subscription_by_id(msisdn, subscriptionID)
            if sdata.get('status') == 'NOT_FOUND':
                skipped_count += 1
                continue
        except Exception as e:
            print(f"Error fetching subscription for {msisdn}: {e}")
            skipped_count += 1
            continue

        # Safe payment fetch
        try:
            paymentVerify = get_payment_list_by_subscription_id(msisdn, subscriptionID)
        except Exception as e:
            print(f"Error fetching payment list for {msisdn}: {e}")
            skipped_count += 1
            continue

        if not paymentVerify:
            skipped_count += 1
            continue

        last_payment = paymentVerify[-1]
        if last_payment.get('status') != 'SUCCEEDED_PAYMENT':
            skipped_count += 1
            continue

        # Parse dates safely
        dueDate_str = last_payment.get('dueDate')
        trxTime_str = last_payment.get('trxTime')

        try:
            dueDate_datetime = parser.isoparse(dueDate_str).replace(tzinfo=timezone.utc)
            if trxTime_str:
                trxTime_obj = parser.isoparse(trxTime_str).replace(tzinfo=timezone.utc)
            else:
                trxTime_obj = None

            if not (eight_days_ago <= dueDate_datetime <= now):
                skipped_count += 1
                continue

        except Exception as e:
            print(f"Error parsing dates for {msisdn}: {e}")
            skipped_count += 1
            continue

        # Append webhook object
        webhook_objs.append(
            WebHook(
                subscriptionId=subscriptionID,
                dueDate=dueDate_datetime.date(),
                paymentStatus=last_payment.get('status'),
                amount=last_payment.get('amount'),
                trxId=last_payment.get('trxId'),
                trxDate=trxTime_obj,
                payer=sdata.get('payer'),
                subscriptionRequestId=last_payment.get('subscriptionRequestId'),
                subscriptionStatus=sdata.get('status'),
                paymentId=last_payment.get('id'),
                timeStamp=now,
                isVerified=True
            )
        )
        saved_count += 1

    # Bulk insert safely
    if webhook_objs:
        from django.db import transaction
        try:
            with transaction.atomic():
                WebHook.objects.bulk_create(webhook_objs)
        except Exception as e:
            print(f"Error saving webhooks to DB: {e}")

    print(f"{saved_count} webhooks saved, {skipped_count} skipped.")
    return {"saved": saved_count, "skipped": skipped_count}

def getOffPaymentInfoAndStoreWebhook(data):
    now = datetime.datetime.now(datetime.timezone.utc)
    eight_days_ago = now - timedelta(days=8)
    webhook_objs = []
    saved_count = 0
    skipped_count = 0

    try:
        for item in data:
            msisdn = item.get('msisdn')
            subscriptionID = item.get('subscriptionID')

            # Skip if no subscription ID
            if not subscriptionID or subscriptionID <= 0:
                skipped_count += 1
                continue

            sdata = get_subscription_by_id(msisdn, subscriptionID)
            if sdata.get('status') == 'NOT_FOUND':
                skipped_count += 1
                continue

            paymentVerify = get_payment_list_by_subscription_id(msisdn, subscriptionID)
            if not paymentVerify:
                skipped_count += 1
                continue

            last_payment = paymentVerify[-1]
            if last_payment.get('status') != 'SUCCEEDED_PAYMENT':
                skipped_count += 1
                continue

            # Parse dates
            dueDate_str = last_payment.get('dueDate')
            trxTime_str = last_payment.get('trxTime')
            try:
                if dueDate_str:
                    dueDate_date = datetime.datetime.strptime(dueDate_str, "%Y-%m-%d").date()
                    dueDate_datetime = datetime.datetime.combine(dueDate_date, datetime.time.min, tzinfo=timezone.utc)
                else:
                    skipped_count += 1
                    continue

                if trxTime_str:
                    trxTime_obj = datetime.datetime.fromisoformat(trxTime_str).replace(tzinfo=timezone.utc)
                else:
                    trxTime_obj = None

                # Check 8-day window
                if not (eight_days_ago <= dueDate_datetime <= now):
                    skipped_count += 1
                    continue

                webhook_objs.append(
                    WebHook(
                        subscriptionId=subscriptionID,
                        dueDate=dueDate_date,
                        paymentStatus=last_payment.get('status'),
                        amount=last_payment.get('amount'),
                        trxId=last_payment.get('trxId'),
                        trxDate=trxTime_obj,
                        payer=sdata.get('payer'),
                        subscriptionRequestId=last_payment.get('subscriptionRequestId'),
                        subscriptionStatus=sdata.get('status'),
                        paymentId=last_payment.get('id'),
                        timeStamp=datetime.datetime.now(),
                        isVerified=True
                    )
                )
                saved_count += 1

            except Exception as e:
                print(f"Error parsing dates for {msisdn}: {e}")
                skipped_count += 1
                continue

        if webhook_objs:
            WebHook.objects.bulk_create(webhook_objs)

        print(f"{saved_count} webhooks saved, {skipped_count} skipped.")
        return {"saved": saved_count, "skipped": skipped_count}

    except Exception as e:
        print("Error in getPaymentInfoAndStoreWebhook:", e)
        traceback.print_exc()
        return {"saved": saved_count, "skipped": skipped_count}


def getPaymentOldInfoAndStoreWebhook(data):
    now = datetime.datetime.now(datetime.timezone.utc)
    eight_days_ago = now - timedelta(days=8)
    try:
        for item in data:
            firstPaymentVerify = False
            msisdn = item.get('msisdn')
            subscriptionID = item.get('subscriptionID')
            subscriptionRequestId = item.get('subscriptionRequestId')
            if subscriptionID is not None and subscriptionID > 0:
                print("Valid subscription ID:", subscriptionID)
                sdata = get_subscription_by_id(msisdn, subscriptionID)
                print(sdata)
                if sdata.get('status') == 'NOT_FOUND':
                    continue
            # if subscriptionRequestId:
                # sqdata =  subscription_query(msisdn, subscriptionRequestId)
                # print(sqdata)
                # if sqdata.get('status') == 'NOT_FOUND':
                  #  continue
                paymentVerify = get_payment_list_by_subscription_id(msisdn, subscriptionID)

                if paymentVerify:
                    paymentVerify = paymentVerify[-1]
                    print(paymentVerify)
                    if paymentVerify.get('status') == 'NOT_FOUND':
                        continue
                    if paymentVerify.get('status') == 'SUCCEEDED_PAYMENT':
                        dueDate = paymentVerify.get('dueDate')
                        trxTime = paymentVerify.get('trxTime')
                        if not trxTime or str(trxTime).strip() != "":
                            try:
                                trxTime_obj = datetime.datetime.fromisoformat(trxTime)
                                trxTime_obj = trxTime_obj.replace(tzinfo=datetime.timezone.utc)
                            except ValueError as e:
                                print(f"Error parsing dueDate: {e}")
                        if not dueDate or str(dueDate).strip() != "":
                            try:
                                dueDate_date = datetime.datetime.strptime(dueDate, "%Y-%m-%d").date()
                                dueDate_datetime = datetime.datetime.combine(dueDate_date, datetime.time.min)
                                dueDate_datetime = dueDate_datetime.replace(tzinfo=datetime.timezone.utc)

                                if eight_days_ago <= dueDate_datetime <= now:
                                    # Do something here
                                    # print(now)
                                    print(dueDate)
                                    # print(eight_days_ago)
                                    paymentStatus = paymentVerify.get('status')
                                    amount = paymentVerify.get('amount')
                                    trxId = paymentVerify.get('trxId')
                                    subscriptionID = paymentVerify.get('subscriptionId')
                                    payer = sdata.get('payer')
                                    subscriptionRequestId = paymentVerify.get('subscriptionRequestId')
                                    subscriptionStatus = sdata.get('status')
                                    paymentId = paymentVerify.get('id')
                                    try:
                                        trxTime_obj = datetime.datetime.fromisoformat(trxTime)
                                        trxTime_obj = trxTime_obj.replace(tzinfo=None)
                                        dueDate_date = datetime.datetime.strptime(dueDate, "%Y-%m-%d").date()
                                        print(dueDate)
                                        print(dueDate_date)
                                        print(trxTime)
                                        print(trxTime_obj)
                                        WebHook.objects.create(
                                            subscriptionId=subscriptionID,
                                            dueDate=dueDate_date,
                                            paymentStatus=paymentStatus,
                                            amount=amount,
                                            trxId=trxId,
                                            trxDate=trxTime_obj,
                                            payer=payer,
                                            subscriptionRequestId=subscriptionRequestId,
                                            subscriptionStatus=subscriptionStatus,
                                            paymentId=paymentId,
                                            timeStamp=datetime.datetime.now(),
                                            isVerified=True
                                        )
                                    except ValueError as e:
                                        print(f"Error parsing webhook: {e}")
                                        print(e)
                                    print(f"save webhook")
                                    firstPaymentVerify = True
                            except Exception as e:
                                print("Error occurred:", str(e))
                                traceback.print_exc()
                        else:
                            print("dueDate is None")
                else:
                    print("Invalid or missing subscription ID.")

        return JsonResponse(data, safe=False)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# ---------- bKash look-ups, retired ----------
# These used to ask bKash for subscriptions and payments that had no webhook row yet. Wordly now takes
# payments through Nagad Direct Debit, and apps.nagad writes a WebHook row for every charge the moment Nagad
# confirms it, so there is nothing to fetch. They answer "not found" and the unpaid-winner crons skip the row.
def get_subscription_by_id(user, subscriptionID):
    return {}


def subscription_query(user, serviceType, subscriptionRequestId):
    return {'status': 'NOT_FOUND'}


def get_payment_list_by_subscription_id(user, serviceType=None, subscriptionId=None):
    return []

def calculate_current_week_dates():
    today = datetime.datetime.now().date()

    # Python weekday: Monday=0 ... Sunday=6
    weekday = today.weekday()

    #  Thursday = 3
    week_start_day = 3

    # calculate how many days since last Thursday
    diff = (weekday - week_start_day) % 7

    start_date = today - timedelta(days=diff)
    end_date = start_date + timedelta(days=6)

    return start_date, end_date

def calculate_weekly_dates():
    input_date = datetime.datetime.now().date()
    weekday = input_date.weekday()
    offset = (weekday + 4) % 7 + 7
    start_date = input_date - timedelta(days=offset)
    end_date = start_date + timedelta(days=6)
    return start_date, end_date

def calculate_sudoku_weekly_dates():
    input_date = datetime.datetime.now().date()
    weekday = input_date.weekday()
    offset = (weekday + 1) % 7
    start_date = input_date - timedelta(days=offset)
    end_date = start_date + timedelta(days=6)
    return start_date, end_date

def calculate_prev_sudoku_weekly_dates():
    # Get current week first
    start_date, end_date = calculate_sudoku_weekly_dates()

    # Previous week = minus 7 days
    prev_start_date = start_date - timedelta(days=7)
    prev_end_date = end_date - timedelta(days=7)

    return prev_start_date, prev_end_date


def calculate_memory_match_dates():
    today = datetime.datetime.now().date()
    yesterday = today - timedelta(days=1)

    # Determine session
    if yesterday.month <= 6:  # Jan to June
        start_date = datetime.date(yesterday.year, 1, 1)
        end_date = datetime.date(yesterday.year, 6, 30)
    else:  # July to Dec
        start_date = datetime.date(yesterday.year, 7, 1)
        end_date = datetime.date(yesterday.year, 12, 31)

    return start_date, end_date

def calculate_sudoku_tournament_dates():
    today = datetime.datetime.now().date()
    yesterday = today - timedelta(days=1)

    # Determine session
    if yesterday.month <= 6:  # Jan to June
        if yesterday.year == 2026 :
            start_date = datetime.date(yesterday.year - 1, 11, 23)
        else:
            start_date = datetime.date(yesterday.year, 1, 1)
        end_date = datetime.date(yesterday.year, 6, 30)
    else:  # July to Dec
        start_date = datetime.date(yesterday.year, 7, 1)
        end_date = datetime.date(yesterday.year, 12, 31)

    return start_date, end_date

def calculate_tournament_dates():
    today = datetime.datetime.now().date()
    yesterday = today - timedelta(days=1)

    # Determine session
    if yesterday.month <= 6:  # Jan to June
        start_date = datetime.date(yesterday.year, 1, 1)
        end_date = datetime.date(yesterday.year, 6, 30)
    else:  # July to Dec
        start_date = datetime.date(yesterday.year, 7, 1)
        end_date = datetime.date(yesterday.year, 12, 31)

    return start_date, end_date

def calculate_charging_dates():
    input_date = datetime.datetime.now().date()
    end_date = input_date - timedelta(days=1)
    start_date = input_date - timedelta(days=1)
    # start_date = datetime.date(2025, 6, 30)
    return start_date, end_date

def write_response_to_file(text):
    now = datetime.datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M%S")
    random_num = random.randint(1000, 9999)
    filename = f"response_{timestamp}_{random_num}.txt"
    directory = os.path.join(BASE_DIR, 'bkashres', 'report', 'response')
    os.makedirs(directory, exist_ok=True)
    filepath = os.path.join(directory, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(text)
    return filepath


class PlayerRawDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        end_date = request.query_params.get('edate')
        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0

        if not start_date or not end_date:
            start_date = date.today()
            end_date = date.today()
        data = {}
        try:
            filters = {
                "date__range": (start_date, end_date)
            }
            if event_id != 0:
                filters["event_id"] = event_id

            if portal_id != 0:
                filters["portal_id"] = portal_id

            # players = QuizPlaySummery.objects.filter(**filters).values()
            players = (
                QuizPlaySummery.objects
                .filter(**filters)
                .order_by("event_id", "serviceType", "portal", "-date")
                .values()
            )
            if not players:
                return JsonResponse({"message": "No records found"}, status=200)

            return JsonResponse(list(players), safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class DailyWinnerNDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        end_date = request.query_params.get('edate')
        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0

        if not start_date or not end_date:
            start_date = date.today() - timedelta(days=1)
            end_date = date.today()
        data = {}
        try:
            filters = {
                "date__range": (start_date, end_date)
            }
            if event_id != 0:
                filters["event_id"] = event_id

            if portal_id != 0:
                filters["portal_id"] = portal_id
            players = DailyWinnerHistoryTemp.objects.filter(**filters).values()
            if not players.exists():
                return JsonResponse({"message": "No records found"}, status=200)
            data = list(players)
            # players.update(msisdn="1877081920")
            # print(filters, "players", players)
            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class WeeklyWinnerNDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        # start_date = request.query_params.get('sdate')
        # end_date = request.query_params.get('edate')
        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0

        start_date, end_date = calculate_weekly_dates()

        if event_id in SUDOKU_EVENTS:
            # Sudoku event → week starts Sunday
            start_date, end_date = calculate_sudoku_weekly_dates()

        print(f"Date Range: {start_date} to {end_date}")
        data = {}
        try:
            filters = {
                "created_at__date__gt": end_date
            }
            if event_id != 0:
                filters["event_id"] = event_id

            if portal_id != 0:
               filters["portal_id"] = portal_id
            players = WeeklyWinnerHistoryTemp.objects.filter(**filters).values()
            if not players.exists():
                return JsonResponse({"message": "No records found"}, status=200)
            data = list(players)
            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class WeeklyWinnerReportDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        end_date = request.query_params.get('edate')
        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0

        if not end_date:
            end_date = date.today() - timedelta(days=1)

        if not start_date : # and not end_date:
            if event_id in SUDOKU_EVENTS:
                # Sudoku event → week starts Sunday
                start_date, end_date = calculate_sudoku_weekly_dates()
            else:
                start_date, end_date = calculate_weekly_dates()

        print(f"Date Range: {start_date} to {end_date}")
        data = {}
        try:
            filters = {
                "week_start_date__range": (start_date, end_date)
            }
            if event_id != 0:
                filters["event_id"] = event_id

            if portal_id != 0:
               filters["portal_id"] = portal_id
            players = WeeklyWinnerHistoryTemp.objects.filter(**filters).values()
            if not players.exists():
                return JsonResponse({"message": "No records found"}, status=200)
            data = list(players)
            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class RevenueNDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        end_date = request.query_params.get('edate')

        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0

        if not start_date or not end_date:
            start_date = date.today() - timedelta(days=1)
            end_date = date.today() - timedelta(days=1)

        try:
            service_type_map = {
                149: 'BCS',
                34: 'Daily',
                75: 'Sports',
                150: 'Tournament',
                151: 'MemoryMatch',
                152: 'SudokuEasy',
                153: 'SudokuMedium',
                154: 'SudokuHard',
                155: 'SudokuExpert',
                134: 'SpellingBee',
                67: 'Wordly',
                79: 'Wordly',
            }
            filters = {
                "date__range": (start_date, end_date)
            }

            if event_id != 0:
                serviceType = service_type_map[event_id]
                filters["serviceType"] = serviceType

            if portal_id != 0:
                filters["portal"] = portal_id

            dailyCharging = DailyCharging.objects.filter(**filters).values()

            # if not dailyCharging.exists():
                # return JsonResponse({"message": "No records found"}, status=200)

            total_succeed_payment = sum(row.get("totalSuccessPayment", 0) for row in dailyCharging)

            return JsonResponse({
                "data": list(dailyCharging),
                "total_succeed_payment": total_succeed_payment
            }, safe=False)

        except Exception as e:
            return Response({"error": str(e)}, status=500)

class TopSudokuWinnerDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        event_id = request.GET.get('event_id', 152)
        # if difficulty not in ['easy', 'medium', 'hard']: difficulty = 'easy'
        # start_date, end_date = calculate_memory_match_dates()
        # difficulties = ["easy", "medium", "hard"]
        start_date, end_date = calculate_sudoku_tournament_dates()
        print(f"Date Range: {start_date} to {end_date}")

        try:
            with connection.cursor() as cursor:
                cursor.callproc('process_sudoku_top_winner_july_by_date_range', [event_id, start_date, end_date])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]


            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)

class TopMemoryMatchWinnerDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        event_id = request.GET.get('event_id', 151)
        difficulty = request.GET.get('difficulty', 'hard')
        # if difficulty not in ['easy', 'medium', 'hard']: difficulty = 'easy'
        start_date, end_date = calculate_memory_match_dates()
        # difficulties = ["easy", "medium", "hard"]
        start_date, end_date = calculate_memory_match_dates()
        print(f"Date Range: {start_date} to {end_date}")

        try:
            with connection.cursor() as cursor:
                cursor.callproc('process_memory_match_top_winner_july_by_date_range', [event_id, difficulty, start_date, end_date])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]


            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class TopWinnerDataAPIView(APIView):
    # authentication_classes = (TokenAuthentication,)
    # permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        start_date, end_date = calculate_tournament_dates()
        print(f"Date Range: {start_date} to {end_date}")
        event_id = int(request.GET.get('event_id', 150))
        if event_id == 0: event_id = 150
        if event_id == 75:
            start_date = datetime.date(2026, 6, 4)
            end_date = datetime.date(2026, 7, 31)

        if event_id == 67 or event_id == 79:
            start_date = datetime.date(2026, 7, 1)
            end_date = datetime.date(2026, 7, 31)
        try:
            with connection.cursor() as cursor:
                if event_id != 67 and event_id != 79:
                    cursor.callproc(
                        'process_quizard_top_winner_by_date_range_july',
                        [event_id, start_date, end_date]
                    )
                else:
                    cursor.callproc(
                        'process_wordly_top_winner_by_date_range_july',
                        [event_id, start_date, end_date]
                    )
                # cursor.callproc('process_quizard_top_winner_by_date_range_july', [event_id, start_date, end_date])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = []
                for row in results:
                    row_dict = dict(zip(columns, row))
                    if "1798533533" in str(row_dict.values()):
                        continue
                    data.append(row_dict)

                # print (data)

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)

class GetOffPaymentBySIdAPIView(APIView):
    def get(self, request, *args, **kwargs):
       # subscriptionID = 73574255     # 68519507    # 62850171
       # msisdn = '01877791854'  # '01756747226'    # '01823368195'

        subscriptionID = 73569227  # 68519507    # 62850171
        msisdn = '01884481974'  # '01756747226'    # '01823368195'

        subscriptionRequestId = "PPAWordly-20251119190713-765031SudokuEasy"
        subscriptionID = 79836764
        msisdn = '01718946715'

        serviceType = 'SudokuEasy'

        try:
            paymentVerify = get_payment_list_by_subscription_id(msisdn, serviceType, subscriptionID)
            print(paymentVerify)
            if paymentVerify:
                paymentVerify = paymentVerify[-1]
                print(paymentVerify)
            return JsonResponse(paymentVerify, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)

class  GetPaymentBySIdAPIView(APIView):
    def get(self, request, *args, **kwargs):
       # subscriptionRequestId = "PPAWordly-20250906180640-561267MemoryMatch"
       # 73574255  1877791854 PPAWordly-20250909170541-551202Wordly
       # 73569227 1884481974
       # subscriptionID = 73279055
       # msisdn =  '01834058040' # '01521367334'  # '01738717972'
       # PPAWordly-20250909170541-551202Wordly
        '''
        subscriptionRequestId = "PPAWordly-20250909160407-227321Wordly"
        subscriptionID = 73574255
        msisdn = '01884481974'

        subscriptionRequestId = "PPAWordly-20250909170541-551202Wordly"
        subscriptionID = 73569227
        msisdn = '01877791854'

        subscriptionRequestId = "PurplePatch-20241017160447-294587"
        subscriptionID = 50966730
        msisdn = '01716248125'


        subscriptionRequestId = "PurplePatch-20240311190745"
        subscriptionID = 32355972
        msisdn = '01521367334'

        subscriptionRequestId = "PurplePatch-20240702160432-315363"
        subscriptionID = 43453911
        msisdn = '01521367334'


        subscriptionRequestId = "PurplePatch-20240328231128"
        subscriptionID = 34071400
        msisdn = '01628505877'

        subscriptionRequestId = "PurplePatch-20240627150321-984090"
        subscriptionID = 42944393
        msisdn = '01718946715'


        subscriptionRequestId = "PPAWordly-20250918001254-851176SpellingBee"
        subscriptionID = 74437407
        msisdn = '01922578711'


        -- has payer : 01738717972
        subscriptionRequestId = "PurplePatch-20240702160432-315363"
        subscriptionID = 43453911
        msisdn = '1521367334'

        -- 26 sep
        subscriptionRequestId = "PPAWordly-20250717231105-107502MemoryMatch"
        subscriptionID = 69058162
        msisdn = '1628505877'

        subscriptionRequestId = "PPAWordly-20250731221007-639517Wordly"
        subscriptionID = 70273076
        msisdn = '1628505877'

        subscriptionRequestId = "PurplePatch-20240702160432-315363"
        subscriptionID = 43453911
        msisdn = '1521367334'

        subscriptionRequestId = "PurplePatch-20250626231144-188088-Tournament"
        subscriptionID = 67336422
        msisdn = '1738717972'

        subscriptionRequestId = "PPAWordly-20250731221007-639517Wordly"
        subscriptionID = 70273076
        msisdn = '1628505877'

        '''

        subscriptionRequestId = "PPAWordly-20250925221059-185463MemoryMatch"
        subscriptionID = 75119443
        msisdn = '1926051722'

        subscriptionRequestId = "PPAWordly-20250717231125-882558MemoryMatch"
        subscriptionID = 69058963
        msisdn = '1718946715'

        subscriptionRequestId = "PPAWordly-20250722160412-192149Wordly"
        subscriptionID = 69544465
        msisdn = '01787977777'

        # (69544465, 69544452)

        # serviceType = 'Wordly'

        subscriptionRequestId = "PPAWordly-20251119190713-765031SudokuEasy"
        subscriptionID = 79836764
        msisdn = '01718946715'
        serviceType = 'SudokuEasy'

        timestamp_now = datetime.datetime.now()

        webhook_objs = []
        try:
           # sdata = get_subscription_by_id(msisdn, subscriptionID)
           # subscriptionRequestId = sdata.get('subscriptionRequestId')
            sqdata = subscription_query(msisdn, serviceType, subscriptionRequestId)
            # sqdata = get_subscription_by_id(msisdn, subscriptionID)
            # return Response(sqdata, status=200)
            paymentVerify = get_payment_list_by_subscription_id(msisdn, serviceType, subscriptionID)
            # return Response(paymentVerify, status=200)
            if paymentVerify:
                paymentVerify = paymentVerify[-1]
                return Response(paymentVerify, status=200)

                dueDate_str = paymentVerify.get('dueDate')
                trxTime_str = paymentVerify.get('trxTime')

                dueDate_date = datetime.date.fromisoformat(dueDate_str) if dueDate_str else None
                trxTime_obj = None
                if trxTime_str:
                    try:
                        trxTime_obj = datetime.datetime.fromisoformat(trxTime_str.replace("Z", "+00:00"))
                    except ValueError:
                        trxTime_obj = parser.isoparse(trxTime_str)

                webhook_objs.append(
                    WebHook(
                        subscriptionId=sqdata.get('id'),
                        dueDate=dueDate_date,
                        paymentStatus=paymentVerify.get('status'),
                        amount=paymentVerify.get('amount', 0),
                        trxId=paymentVerify.get('trxId', ''),
                        trxDate=trxTime_obj,
                        payer=sqdata.get('payer', ''),
                        subscriptionRequestId=subscriptionRequestId,
                        subscriptionStatus=sqdata.get('status', ''),
                        paymentId=paymentVerify.get('id', ''),
                        timeStamp=timestamp_now,
                        isVerified=True
                    )
                )

                if webhook_objs:
                    try:
                        with transaction.atomic():
                          WebHook.objects.bulk_create(webhook_objs, batch_size=1000)
                    except Exception as e_db:
                        print(f"Error saving webhooks to DB: {e_db}")

            return Response(paymentVerify, status=200)

        except Exception as e:
            return Response({"error": str(e)}, status=500)


class ProcessDailyChargingAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        end_date = request.query_params.get('edate')

        if not start_date or not end_date:
            start_date = date.today() - timedelta(days=1)
            end_date = date.today() - timedelta(days=1)

        start_date, end_date = calculate_charging_dates()
        print(f"Date Range: {start_date} to {end_date}")
        data = {}
        current_date = start_date
        try:
            while current_date <= end_date:
                yesterday = current_date.strftime('%Y-%m-%d')
                with connection.cursor() as cursor:
                    cursor.callproc('get_revenue_july_report', [yesterday, yesterday])
                    results = cursor.fetchall()

                    # Fetch column names from cursor description
                    columns = [col[0] for col in cursor.description] if cursor.description else []

                    # Convert query results to dictionary format
                    data = [dict(zip(columns, row)) for row in results] if columns else []
                # remove_daily_winner_history_temp(yesterday)
                for item in data:
                    DailyCharging.objects.create(
                        date=item.get('date'),
                        serviceType=item.get('service_type'),
                        portal=item.get('portal_id'),
                        totalSuccessPayment=item.get('total_succeed_payment'),
                        successPayment40=item.get('succeed_payment_40'),
                        successPayment30=item.get('succeed_payment_30'),
                        successPayment20=item.get('succeed_payment_20'),
                        paidSubscription=item.get('paid_subscription'),
                        totalSubscription=item.get('total_subscription'),  # mapping global_rank to serial_no
                        failedPayment=item.get('failed_payment'),
                        unpaidSubscription=item.get('unpaid_subscription'),
                        churn=item.get('churn'),
                        paidChurn=item.get('paid_churn'),
                        unpaidChurn=item.get('unpaid_churn'),
                        renewPayment=item.get('renew_payment'),
                        renewFailedPayment=item.get('renew_failed_payment'),
                        paidBase=item.get('paid_base'),
                        openingBase=item.get('opening_base') or 0,
                        closingBase=item.get('closing_base')
                    )
                current_date += timedelta(days=1)
                print(current_date)
        # return JsonResponse(data, safe=False)
        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)

class ProcessOffCronDailyChargingAPIView(APIView):
    def get(self, request, *args, **kwargs):
        # Define range
        start_date = date(2024, 10, 30)
        end_date = date(2024, 11, 29)

        # all_data = []
        objs = []
        inserted_count = 0
        fetched_count = 0

        try:
            current_date = start_date
            while current_date <= end_date:
                with connection.cursor() as cursor:
                    cursor.callproc('get_revenue_july_report', [current_date, current_date])

                    # First result set
                    results = cursor.fetchall()
                    columns = [col[0] for col in cursor.description] if cursor.description else []
                    records = [dict(zip(columns, row)) for row in results] if columns else []

                    # all_data.extend(records)
                    fetched_count += len(records)   # ✅ accumulate count

                    # Drain remaining result sets
                    while cursor.nextset():
                        cursor.fetchall()

                # Bulk insert only if record does not already exist
                for item in records:
                    exists = DailyCharging.objects.filter(
                        date=item.get('date'),
                        serviceType=item.get('service_type'),
                        portal=item.get('portal_id')
                    ).exists()
                    if not exists:
                        objs.append(DailyCharging(
                            date=item.get('date'),
                            serviceType=item.get('service_type'),
                            portal=item.get('portal_id'),
                            totalSuccessPayment=item.get('total_succeed_payment'),
                            successPayment40=item.get('succeed_payment_40'),
                            successPayment30=item.get('succeed_payment_30'),
                            successPayment20=item.get('succeed_payment_20'),
                            paidSubscription=item.get('paid_subscription'),
                            totalSubscription=item.get('total_subscription'),
                            failedPayment=item.get('failed_payment'),
                            unpaidSubscription=item.get('unpaid_subscription'),
                            churn=item.get('churn'),
                            paidChurn=item.get('paid_churn'),
                            unpaidChurn=item.get('unpaid_churn'),
                            renewPayment=item.get('renew_payment'),
                            renewFailedPayment=item.get('renew_failed_payment'),
                            paidBase=item.get('paid_base')or 0,
                            openingBase=item.get('opening_base') or 0,
                            closingBase=item.get('closing_base') or 0
                        ))

                print(current_date.strftime('%Y-%m-%d'))
                current_date += timedelta(days=1)   # ✅ inside loop

            if objs:
                DailyCharging.objects.bulk_create(objs)
                inserted_count = len(objs)

            return JsonResponse({
                "success": True,
                "message": "Data processed successfully",
                "fetched": fetched_count,
                "inserted": inserted_count
            }, status=200)

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)


class ProcessCronDailyChargingAPIView(APIView):
    def get(self, request, *args, **kwargs):
        yesterday = (date.today() - timedelta(days=1)).strftime('%Y-%m-%d')
        all_data = []
        inserted_count = 0
        fetched_count = 0

        try:
            with connection.cursor() as cursor:
                cursor.callproc('get_revenue_july_report', [yesterday, yesterday])

                # First result set
                results = cursor.fetchall()
                columns = [col[0] for col in cursor.description] if cursor.description else []
                records = [dict(zip(columns, row)) for row in results] if columns else []

                all_data.extend(records)
                fetched_count = len(records)  # Count fetched rows

                # Drain remaining result sets to prevent "commands out of sync"
                while cursor.nextset():
                    cursor.fetchall()

            # Bulk insert only if record does not already exist
            objs = []
            for item in records:
                exists = DailyCharging.objects.filter(
                    date=item.get('date'),
                    serviceType=item.get('service_type'),
                    portal=item.get('portal_id')
                ).exists()
                if not exists:
                    objs.append(
                        DailyCharging(
                            date=item.get('date'),
                            serviceType=item.get('service_type'),
                            portal=item.get('portal_id'),
                            totalSuccessPayment=item.get('total_succeed_payment'),
                            successPayment40=item.get('succeed_payment_40'),
                            successPayment35=item.get('succeed_payment_35'),
                            successPayment30=item.get('succeed_payment_30'),
                            successPayment25=item.get('succeed_payment_25'),
                            successPayment20=item.get('succeed_payment_20'),
                            successPayment5=item.get('succeed_payment_5'),
                            paidSubscription=item.get('paid_subscription'),
                            totalSubscription=item.get('total_subscription'),
                            failedPayment=item.get('failed_payment'),
                            unpaidSubscription=item.get('unpaid_subscription'),
                            churn=item.get('churn'),
                            paidChurn=item.get('paid_churn'),
                            unpaidChurn=item.get('unpaid_churn'),
                            renewPayment=item.get('renew_payment'),
                            renewFailedPayment=item.get('renew_failed_payment'),
                            paidBase=item.get('paid_base') or 0,
                            openingBase=item.get('opening_base') or 0,
                            closingBase=item.get('closing_base') or 0,
                        )
                    )

            if objs:
                DailyCharging.objects.bulk_create(objs)
                inserted_count = len(objs)

            return JsonResponse({
                "success": True,
                "message": "Data processed successfully",
                "fetched": fetched_count,
                "inserted": inserted_count
            }, status=200)

        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)


class WeeklyRevenueNDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        end_date = request.query_params.get('edate')
        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0

        if not start_date or not end_date:
            start_date, end_date = calculate_charging_dates()
            print(f"Date Range: {start_date} to {end_date}")

        data = {}
        try:
            service_type_map = {
                149: 'BCS',
                34: 'Daily',
                75: 'Sports',
                150: 'Tournament',
                151: 'MemoryMatch',
                152: 'SudokuEasy',
                153: 'SudokuMedium',
                154: 'SudokuHard',
                155: 'SudokuExpert',
                134: 'SpellingBee',
                67: 'Wordly',
                79: 'Wordly',  # multiple IDs pointing to same service
            }

            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM weekly_charging_revenue_july_by_week_wise_date_frame(%s, %s)",
                    [start_date, end_date]
                )

                all_rows = []
                while True:
                    if cursor.description:
                        rows = cursor.fetchall()
                        cols = [col[0] for col in cursor.description]
                        all_rows.extend([dict(zip(cols, row)) for row in rows])  # extend instead of append
                    if not cursor.nextset():
                        break

               # print("ALL SP rows:", all_rows)
                data = all_rows

            if event_id != 0:
                serviceType = service_type_map[event_id]
                data = [row for row in data if row.get("serviceType") == serviceType]

            if portal_id != 0:
                data = [row for row in data if row.get("portal_id") == portal_id]

            total_succeed_payment = sum(row.get("totalSuccessPayment", 0) for row in data)
            print(total_succeed_payment)
            return JsonResponse({
                "data": data,
                "total_succeed_payment": total_succeed_payment
            }, safe=False)

        except Exception as e:
            return Response({"error": str(e)}, status=500)

class DailyAllWinnerDataAPIView(APIView):

    # authentication_classes = (TokenAuthentication,)
    # permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        start_date = date.today() - timedelta(days=1)
        end_date = start_date
        data = {}
        try:
            filters = {
                "date__range": (start_date, end_date)
            }
            players = DailyWinnerHistoryTemp.objects.filter(**filters).exclude(msisdn__endswith='1798533533').order_by("event_id", "category").values()
            if not players.exists():
                return JsonResponse({"message": "No records found"}, status=200)
            data = list(players)
            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class WeeklyAllOffWinnerDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")
        data = {}
        try:
            filters = {
                "week_start_date__range": (start_date, start_date)
                # "week_start_date__gte": start_date
            }
            # players = WeeklyWinnerHistoryTemp.objects.filter(**filters).exclude(event_id=150).order_by("event_id", "category").values()
            players = (
                WeeklyWinnerHistoryTemp.objects
                .filter(**filters)
                .exclude(event_id=150)  # 👈 exclude condition
                .order_by("event_id", "category")
                .values()
            )
            if not players.exists():
                return JsonResponse({"message": "No records found"}, status=200)
            data = list(players)
            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

class WeeklyAllWinnerDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date, end_date = calculate_weekly_dates()
        start_sun_date, end_sat_date = calculate_sudoku_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")
        data = {}
        try:
            filters = {
                "week_start_date__range": (start_date, start_date)
                # "week_start_date__gte": start_date
            }
            # players = WeeklyWinnerHistoryTemp.objects.filter(**filters).exclude(event_id=150).order_by("event_id", "category").values()
            other_players_qs = (
                WeeklyWinnerHistoryTemp.objects
                .filter(**filters)
                .exclude(event_id=150)  # 👈 exclude condition
                .order_by("event_id", "category")
                .values()
            )

            # Sudoku — Sunday Start
            sudoku_players_qs = WeeklyWinnerHistoryTemp.objects.filter(
                event_id__in=SUDOKU_EVENTS,
                week_start_date__range=(start_sun_date, start_sun_date)
            ).order_by("event_id", "category").values()

            # Convert QuerySets to list safely
            sudoku_players = list(sudoku_players_qs) if sudoku_players_qs.exists() else []
            other_players = list(other_players_qs) if other_players_qs.exists() else []

            # Combine both
            players = sudoku_players + other_players

            if not players:
                return JsonResponse({"message": "No records found"}, status=200)

            return JsonResponse(players, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class ProcessCronWeeklyWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        event_list = [34, 75, 149, 150, 134, 67]
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")

        try:
            total_fetched = 0
            to_insert = []

            with connection.cursor() as cursor:
                for event_id in event_list:
                    # Call correct SP
                    if event_id != 67:
                        cursor.callproc(
                            'process_quizard_top_winner_by_date_range_july',
                            [event_id, start_date, end_date]
                        )
                    else:
                        cursor.callproc(
                            'process_wordly_top_winner_by_date_range_july',
                            [event_id, start_date, end_date]
                        )

                    results = cursor.fetchall()
                    columns = [col[0] for col in cursor.description] if cursor.description else []

                    # Drain remaining result sets safely
                    while cursor.nextset():
                        pass

                    data = [dict(zip(columns, row)) for row in results] if columns else []
                    total_fetched += len(data)

                    # Collect rows for bulk insert
                    for row in data:
                        to_insert.append(
                            WeeklyWinnerHistoryTemp(
                                msisdn=row.get('msisdn'),
                                event_id=event_id,
                                portal_id=row.get('portal_id', 0),
                                week_start_date=row.get('week_start_date'),
                                week_end_date=row.get('week_end_date'),
                                payer=row.get('payer'),
                                category=row.get('category'),
                                service_type=row.get('service_type'),
                                user_id=row.get('user_id', 0),
                                right_count=row.get('right_count', 0),
                                time_taken=row.get('time_taken', 0),
                                serial_no=row.get('global_rank', 0),
                                status=row.get('status', 1),
                                created_at=datetime.datetime.now()
                            )
                        )
                # --- Step 2: filter out duplicates per row ---
                existing_rows = WeeklyWinnerHistoryTemp.objects.filter(
                    msisdn__in=[obj.msisdn for obj in to_insert],
                    event_id__in=[obj.event_id for obj in to_insert],
                    week_start_date__in=[obj.week_start_date for obj in to_insert]
                ).values_list(
                    "msisdn", "event_id", "week_start_date"
                )

                existing_keys = set(existing_rows)

                new_objects = [
                    obj for obj in to_insert
                    if (obj.msisdn, obj.event_id, obj.week_start_date)
                       not in existing_keys
                ]

              #  Bulk create new records
                if new_objects:
                   WeeklyWinnerHistoryTemp.objects.bulk_create(new_objects, batch_size=500)

                return JsonResponse({
                    "total_fetched_records": total_fetched,
                    "total_inserted_records": len(new_objects),
                    "total_events": len(event_list),
                    # "data": to_insert,
                }, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)



class ProcessCronWeeklyMemoryMatchWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        event_list = [151]
        start_date, end_date = calculate_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")

        try:
            total_fetched = 0
            to_insert = []

            with connection.cursor() as cursor:
                for event_id in event_list:
                    # Call correct SP
                    cursor.callproc(
                        'process_memory_weekly_july_by_cat_and_date_range',
                        [event_id, start_date, end_date]
                    )
                    results = cursor.fetchall()
                    columns = [col[0] for col in cursor.description] if cursor.description else []

                    # Drain remaining result sets safely
                    while cursor.nextset():
                        pass

                    data = [dict(zip(columns, row)) for row in results] if columns else []
                    total_fetched += len(data)

                    # Collect rows for bulk insert
                    for row in data:
                        to_insert.append(
                            WeeklyWinnerHistoryTemp(
                                msisdn=row.get('msisdn'),
                                event_id=event_id,
                                portal_id=row.get('portal_id', 0),
                                week_start_date=row.get('week_start_date'),
                                week_end_date=row.get('week_end_date'),
                                payer=row.get('payer'),
                                category=row.get('category'),
                                service_type=row.get('service_type'),
                                user_id=row.get('user_id', 0),
                                right_count=row.get('right_count', 0),
                                time_taken=row.get('time_taken', 0),
                                serial_no=row.get('global_rank', 0),
                                status=row.get('status', 1),
                                created_at=datetime.datetime.now()
                            )
                        )
                # --- Step 2: filter out duplicates per row ---
                existing_rows = WeeklyWinnerHistoryTemp.objects.filter(
                    msisdn__in=[obj.msisdn for obj in to_insert],
                    event_id__in=[obj.event_id for obj in to_insert],
                    category__in=[obj.category for obj in to_insert],
                    week_start_date__in=[obj.week_start_date for obj in to_insert]
                ).values_list(
                    "msisdn", "event_id", "category", "week_start_date"
                )

                existing_keys = set(existing_rows)

                new_objects = [
                    obj for obj in to_insert
                    if (obj.msisdn, obj.event_id, obj.category, obj.week_start_date)
                       not in existing_keys
                ]

                # print(existing_keys)

              #  Bulk create new records
                if new_objects:
                  WeeklyWinnerHistoryTemp.objects.bulk_create(new_objects, batch_size=500)

                return JsonResponse({
                    "total_fetched_records": total_fetched,
                    "total_inserted_records": len(new_objects),
                    "total_events": len(event_list),
                    # "data": to_insert,
                }, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class ProcessCronWeeklySudokuWinnerAPIView(APIView):
    def get(self, request, *args, **kwargs):
        event_list = [152, 153, 154, 155]
        start_date, end_date = calculate_sudoku_weekly_dates()
        print(f"Date Range: {start_date} to {end_date}")

        try:
            total_fetched = 0
            to_insert = []

            with connection.cursor() as cursor:
                for event_id in event_list:
                    # Call correct SP
                    cursor.callproc(
                        'process_memory_weekly_july_by_cat_and_date_range',
                        [event_id, start_date, end_date]
                    )
                    results = cursor.fetchall()
                    columns = [col[0] for col in cursor.description] if cursor.description else []

                    # Drain remaining result sets safely
                    while cursor.nextset():
                        pass

                    data = [dict(zip(columns, row)) for row in results] if columns else []
                    total_fetched += len(data)

                    # Collect rows for bulk insert
                    for row in data:
                        to_insert.append(
                            WeeklyWinnerHistoryTemp(
                                msisdn=row.get('msisdn'),
                                event_id=event_id,
                                portal_id=row.get('portal_id', 0),
                                week_start_date=row.get('week_start_date'),
                                week_end_date=row.get('week_end_date'),
                                payer=row.get('payer'),
                                category=row.get('category'),
                                service_type=row.get('service_type'),
                                user_id=row.get('user_id', 0),
                                right_count=row.get('right_count', 0),
                                time_taken=row.get('time_taken', 0),
                                serial_no=row.get('global_rank', 0),
                                status=row.get('status', 1),
                                created_at=datetime.datetime.now()
                            )
                        )
                # --- Step 2: filter out duplicates per row ---
                existing_rows = WeeklyWinnerHistoryTemp.objects.filter(
                    msisdn__in=[obj.msisdn for obj in to_insert],
                    event_id__in=[obj.event_id for obj in to_insert],
                    category__in=[obj.category for obj in to_insert],
                    week_start_date__in=[obj.week_start_date for obj in to_insert]
                ).values_list(
                    "msisdn", "event_id", "category", "week_start_date"
                )

                existing_keys = set(existing_rows)

                new_objects = [
                    obj for obj in to_insert
                    if (obj.msisdn, obj.event_id, obj.category, obj.week_start_date)
                       not in existing_keys
                ]

                # print(existing_keys)

              #  Bulk create new records
                if new_objects:
                  WeeklyWinnerHistoryTemp.objects.bulk_create(new_objects, batch_size=500)

                return JsonResponse({
                    "total_fetched_records": total_fetched,
                    "total_inserted_records": len(new_objects),
                    "total_events": len(event_list),
                    # "data": to_insert,
                }, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class GetMonthlyCMSRevenueDataAPIView(APIView):
        def get(self, request, *args, **kwargs):
            start_date = request.query_params.get('sdate')
            end_date = request.query_params.get('edate')
            yesterday = date.today() - timedelta(days=1)

            try:
                event_id = int(request.GET.get('event_id', 0))
            except ValueError:
                event_id = 0

            try:
                portal_id = int(request.GET.get('portal_id', 0))
            except ValueError:
                portal_id = 0

            service_type_map = {
                149: 'BCS',
                34: 'Daily',
                75: 'Sports',
                150: 'Tournament',
                151: 'MemoryMatch',
                152: 'SudokuEasy',
                153: 'SudokuMedium',
                154: 'SudokuHard',
                155: 'SudokuExpert',
                134: 'SpellingBee',
                67: 'Wordly',
                79: 'Wordly',  # multiple IDs pointing to same service
            }
            serviceType = ''
            if event_id != 0:
                serviceType = service_type_map[event_id]


            try:
                start_date = date.fromisoformat(start_date) if start_date else None
            except ValueError:
                return Response({"error": "Invalid start date format. Use YYYY-MM-DD."}, status=400)

            try:
                end_date = date.fromisoformat(end_date) if end_date else None
            except ValueError:
                return Response({"error": "Invalid end date format. Use YYYY-MM-DD."}, status=400)

            # Default: yesterday if not provided

            if not start_date:
                start_date = yesterday
            if not end_date or end_date >= date.today():
                end_date = yesterday

            # Ensure start_date is not after end_date
            if start_date > end_date:
                start_date = end_date

            try:

                with connection.cursor() as cursor:
                    if serviceType:
                        cursor.callproc(
                            'getm_cms_monthly_revenue_by_service_date_range',
                            [start_date, end_date, serviceType]
                        )
                    elif portal_id != 0:
                        cursor.callproc(
                            'getm_cms_monthly_revenue_by_portal_date_range',
                            [start_date, end_date, portal_id]
                        )
                    else:
                        cursor.callproc('getm_cms_monthly_revenue_by_date_range', [start_date, end_date])
                    results = cursor.fetchall()

                    columns = [col[0] for col in cursor.description]

                    data = [dict(zip(columns, row)) for row in results]

                return JsonResponse(data, safe=False)

            except Exception as e:
                # Handle exceptions that might occur during the database query
                return Response({"error": str(e)}, status=500)


class GetOldMonthlyCMSRevenueDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        end_date = request.query_params.get('edate')

        if not start_date or not end_date:
            start_date = date.today() - timedelta(days=1)
            end_date = date.today() - timedelta(days=1)

        if end_date == date.today():
            end_date = date.today() - timedelta(days=1)

        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0

        service_type_map = {
            149: 'BCS',
            34: 'Daily',
            75: 'Sports',
            150: 'Tournament',
            151: 'MemoryMatch',
            152: 'SudokuEasy',
            153: 'SudokuMedium',
            154: 'SudokuHard',
            155: 'SudokuExpert',
            134: 'SpellingBee',
            67: 'Wordly',
            79: 'Wordly',  # multiple IDs pointing to same service
        }



        try:
            filters = {
                "date__range": (start_date, end_date)
            }
            dailyCharging = DailyCharging.objects.filter(**filters).values()

            # if not dailyCharging.exists():
            # return JsonResponse({"message": "No records found"}, status=200)

            multipliers = {
                "successPayment40": 40,
                "successPayment30": 30,
                "successPayment20": 20,
            }

            monthlyRevenueAmount = sum(
                row.get(key, 0) * multiplier
                for row in dailyCharging
                for key, multiplier in multipliers.items()
            )

            totalRegisteredUser = sum(row.get("failedPayment", 0) for row in dailyCharging)

            totalSubscribedUser = sum(row.get("paidBase", 0) for row in dailyCharging)

            totalUser = sum(row.get("closingBase", 0) for row in dailyCharging)

            userRententionRate = sum(row.get("closingBase", 0) for row in dailyCharging)
            # total_succeed_payment = sum(row.get("totalSuccessPayment", 0) for row in dailyCharging)

            return JsonResponse({
                "data": list(dailyCharging),
                "total_succeed_payment": monthlyRevenueAmount
            }, safe=False)

        except Exception as e:
            return Response({"error": str(e)}, status=500)


class GetMonthlyCMSFinanceRevenueDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        end_date = request.query_params.get('edate')
        yesterday = date.today() - timedelta(days=1)

        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0

        service_type_map = {
            149: 'BCS',
            34: 'Daily',
            75: 'Sports',
            150: 'Tournament',
            151: 'MemoryMatch',
            152: 'SudokuEasy',
            153: 'SudokuMedium',
            154: 'SudokuHard',
            155: 'SudokuExpert',
            134: 'SpellingBee',
            67: 'Wordly',
            79: 'Wordly',  # multiple IDs pointing to same service
        }
        serviceType = ''
        if event_id != 0:
            serviceType = service_type_map[event_id]

        try:
            start_date = date.fromisoformat(start_date) if start_date else None
        except ValueError:
            return Response({"error": "Invalid start date format. Use YYYY-MM-DD."}, status=400)

        try:
            end_date = date.fromisoformat(end_date) if end_date else None
        except ValueError:
            return Response({"error": "Invalid end date format. Use YYYY-MM-DD."}, status=400)

        # Default: yesterday if not provided

        if not start_date:
            start_date = yesterday
        if not end_date or end_date >= date.today():
            end_date = yesterday

        # Ensure start_date is not after end_date
        if start_date > end_date:
            start_date = end_date

        try:
            with connection.cursor() as cursor:
                if serviceType:
                    cursor.callproc(
                        'getm_cms_finanace_rev_by_event_date_range',
                        [start_date, end_date, serviceType]
                )
                elif portal_id != 0:
                    cursor.callproc(
                        'getm_cms_finanace_rev_by_portal_date_range',
                        [start_date, end_date, portal_id]
                    )
                else:
                    cursor.callproc('getm_cms_finanace_rev_by_date_range', [start_date, end_date])

                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class GetCurrentMonthCMSDashboardDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        yesterday = date.today() - timedelta(days=1)

        # Start of the month for yesterday
        start_date = yesterday.replace(day=1)

        # End of the month for yesterday
        last_day = calendar.monthrange(yesterday.year, yesterday.month)[1]
        end_date = yesterday.replace(day=last_day)

        if not end_date or end_date >= date.today():
            end_date = yesterday

       # print(start_date)
       # print(end_date)

        try:

            with connection.cursor() as cursor:
                cursor.callproc('getm_cms_dashboard_revenue_by_date_range', [start_date, end_date])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class GetYesterdayCMSEmailDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        yesterday = date.today() - timedelta(days=1)
        try:

            with connection.cursor() as cursor:
                cursor.callproc('getm_revenue_email_by_date', [yesterday])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class GetDailyCMSGrowthRevenueDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        yesterday = date.today() - timedelta(days=1)
        if not start_date:
            start_date = yesterday
        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0

        service_type_map = {
            149: 'BCS',
            34: 'Daily',
            75: 'Sports',
            150: 'Tournament',
            151: 'MemoryMatch',
            152: 'SudokuEasy',
            153: 'SudokuMedium',
            154: 'SudokuHard',
            155: 'SudokuExpert',
            134: 'SpellingBee',
            67: 'Wordly',
            79: 'Wordly',  # multiple IDs pointing to same service
        }
        serviceType = ''
        if event_id != 0:
            serviceType = service_type_map[event_id]
        try:

            with connection.cursor() as cursor:
                if serviceType:
                    cursor.callproc(
                        'getm_growth_revenue_by_date_and_service_type',[start_date, serviceType]
                    )
                elif portal_id != 0:
                    cursor.callproc(
                        'getm_growth_revenue_by_date_and_portal',[start_date, portal_id]
                    )
                else:
                    cursor.callproc('getm_growth_revenue_by_date', [start_date])

                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class GetPlayerInsightDataAPIView(APIView):
        def get(self, request, *args, **kwargs):
            start_date = request.query_params.get('sdate')
            yesterday = date.today() - timedelta(days=1)
            if not start_date:
                start_date = yesterday

            try:
                event_id = int(request.GET.get('event_id', 0))
            except ValueError:
                event_id = 0

            try:
                portal_id = int(request.GET.get('portal_id', 0))
            except ValueError:
                portal_id = 0

            try:
                with connection.cursor() as cursor:
                    # -------------------------------
                    # First SP: daily growth insights
                    # -------------------------------
                    if event_id != 0:
                        cursor.callproc('getm_growth_player_insight_by_date_and_service_type',
                                        [start_date, start_date, event_id])
                    elif portal_id != 0:
                        cursor.callproc('getm_growth_player_insight_by_date_and_portal',
                                        [start_date, start_date, portal_id])
                    else:
                        cursor.callproc('getm_growth_player_insight_by_date',
                                        [start_date, start_date])

                    # Fetch first result set
                    results = cursor.fetchall()
                    columns = [col[0] for col in cursor.description]
                    data = [dict(zip(columns, row)) for row in results]

                    # Drain remaining result sets
                    while cursor.nextset():
                        cursor.fetchall()

                    # -------------------------------
                    # Second SP: total/summed data
                    # -------------------------------
                    if event_id != 0:
                        cursor.callproc('getm_growth_total_player_insight_by_date_and_service',
                                        [start_date, start_date, event_id])
                    elif portal_id != 0:
                        cursor.callproc('getm_growth_total_player_insight_by_date_and_portal',
                                        [start_date, start_date, portal_id])
                    else:
                        cursor.callproc('getm_growth_total_player_insight_by_date',
                                        [start_date, start_date])

                    results = cursor.fetchall()
                    columns = [col[0] for col in cursor.description]
                    data_sum = [dict(zip(columns, row)) for row in results]

                    # Drain remaining result sets again
                    while cursor.nextset():
                        cursor.fetchall()

                # -----------------------------
                # Aggregate / Summary
                # -----------------------------
                sums = {
                    "today_players": 0,
                    "growth_percentage": "",
                    "total_msisdn_count": 0,
                    "round_number_sum": 0,
                    "right_count_sum": 0,
                    "time_taken_sum": 0
                }
                msisdn_set = set()

                # Take totals from SP if available
                if data_sum:
                    sum_item = data_sum[0]
                    sums['today_players'] = sum_item.get('today_players', 0)
                    sums['growth_percentage'] = str(sum_item.get('growth_percentage', 0)) + '%'

                # Accumulate numeric sums and collect unique msisdn
                for item in data:
                    sums["round_number_sum"] += int(item.get("round_number") or 0)
                    sums["right_count_sum"] += int(item.get("right_count") or 0)
                    sums["time_taken_sum"] += int(item.get("time_taken") or 0)

                    if "msisdn" in item and item["msisdn"]:
                        msisdn_set.add(item["msisdn"])

                sums["total_msisdn_count"] = len(msisdn_set)

                # -----------------------------
                # Prepare JSON response
                # -----------------------------
                response = {
                    "summary": sums , # aggregated totals
                    "details": data  # original rows
                }

                return JsonResponse(response, safe=False)

            except Exception as e:
                return Response({"error": str(e)}, status=500)


class GetWinnerInsightDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get('sdate')
        yesterday = date.today() - timedelta(days=1)
        if not start_date:
            start_date = yesterday

        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0
        try:

            with connection.cursor() as cursor:
                if event_id != 0:
                    cursor.callproc(
                        'getm_growth_total_winner_insight_by_date_and_service', [start_date, start_date, event_id]
                    )
                elif portal_id != 0:
                    cursor.callproc(
                        'getm_growth_total_winner_insight_by_date_and_portal', [start_date, start_date, portal_id]
                    )
                else:
                    cursor.callproc('getm_growth_total_winner_insight_by_date', [start_date, start_date])

                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class GetDailyLeaderboardDataAPIView(APIView):
    # authentication_classes = (TokenAuthentication,)
    # permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        sdate = request.query_params.get('sdate') or request.query_params.get('date')
        edate = request.query_params.get('edate')
        if not sdate:
            sdate = date.today()
        try:
            with connection.cursor() as cursor:
                # cursor.callproc('get_yesterday_leaderboard')
                if edate:
                    cursor.callproc('get_daily_leaderboard_by_range', [sdate, edate])
                else:
                    cursor.callproc('get_yesterday_leaderboard', [sdate])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = []
                for row in results:
                    row_dict = dict(zip(columns, row))
                    if "1798533533" in str(row_dict.values()):
                        continue
                    data.append(row_dict)

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class GetWeeklyLeaderboardDataAPIView(APIView):
    # authentication_classes = (TokenAuthentication,)
    # permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        sdate = request.query_params.get('sdate') or request.query_params.get('date')
        edate = request.query_params.get('edate')
        if not sdate:
            sdate = date.today()
        try:
            with connection.cursor() as cursor:
                # cursor.callproc('get_weekly_leaderboard')
                if edate:
                    cursor.callproc('get_weekly_leaderboard_by_range', [sdate, edate])
                else:
                    cursor.callproc('get_weekly_leaderboard', [sdate])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = []
                for row in results:
                    row_dict = dict(zip(columns, row))
                    if "1798533533" in str(row_dict.values()):
                        continue
                    data.append(row_dict)

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)

def normalize_msisdn(msisdn):
    # Remove spaces and plus signs for consistency
    msisdn = msisdn.replace(" ", "").replace("+", "")

    # If starts with '880', remove it
    if msisdn.startswith("880"):
        msisdn = msisdn[3:]

    # If starts with '0', remove it
    if msisdn.startswith("0"):
        msisdn = msisdn[1:]

    # Ensure final format is 10 digits and starts with 1
    if len(msisdn) == 10 and msisdn[0] == "1":
        return msisdn
    return ""

class PlayerFreeQuizDataAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        start_date = request.query_params.get("sdate")
        end_date = request.query_params.get("edate")

        msisdn = request.GET.get("msisdn", "").strip()

        try:
            event_id = int(request.GET.get("event_id", 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get("portal_id", 0))
        except ValueError:
            portal_id = 0

        yesterday = date.today() - timedelta(days=1)
        if not start_date or not end_date:
            start_date = yesterday
            end_date = yesterday
        data = {}
        excluded_events = get_all_event_list()
        try:
            filters = {"date__range": (start_date, end_date)}
            if event_id != 0:
                filters["event_id"] = event_id

            if portal_id != 0:
                filters["portal_id"] = portal_id

            if msisdn:
                filters["msisdn"] = normalize_msisdn(msisdn)

            # players = QuizPlaySummery.objects.filter(**filters).values()
            players = (
                QuizPlaySummery.objects.filter(**filters)
                .exclude(event_id__in=excluded_events)
                .order_by("event_id", "serviceType", "portal", "-date")
                .values()
            )
            if not players:
                return JsonResponse({"message": "No records found"}, status=200)

            return JsonResponse(list(players), safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class GetMidWeekLeaderboardDataAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        sdate_str = request.query_params.get('sdate')
        msisdn = request.GET.get("msisdn", "").strip()
        try:
            if msisdn:
                msisdn = normalize_msisdn(msisdn)
            if sdate_str:
                sdate = datetime.datetime.strptime(sdate_str, "%Y-%m-%d").date()
            else:
                sdate = date.today()
            if not sdate:
                sdate = date.today()
            if sdate.weekday() not in (5, 6):
                raise ValueError("sdate must be Saturday or Sunday!")
        except ValueError as e:
            return Response({"error": str(e)}, status=500)
        try:
            with connection.cursor() as cursor:
                # cursor.callproc('get_weekly_leaderboard')
                cursor.callproc('get_mid_weekly_leaderboard_by_user', [sdate, msisdn])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = []
                for row in results:
                    row_dict = dict(zip(columns, row))
                    if "1798533533" in str(row_dict.values()):
                        continue
                    data.append(row_dict)

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class GetUnpaidDailyLeaderboardDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        sdate = request.query_params.get('date')
        msisdn = request.GET.get("msisdn", "").strip()
        if not sdate:
            sdate = date.today() - timedelta(days=1)
        if msisdn:
            msisdn = normalize_msisdn(msisdn)
        try:
            with connection.cursor() as cursor:
                # cursor.callproc('get_weekly_leaderboard')
                cursor.callproc('process_unpaid_info_july_by_date', [sdate])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

                if msisdn:
                    data = [row for row in data if row.get('msisdn') == msisdn]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class GetUserDailyQuizExceptTournamentLeaderboardData(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        sdate = request.query_params.get('date')
        msisdn = request.GET.get("msisdn", "").strip()
        if not sdate:
            sdate = date.today()
        if msisdn:
            msisdn = normalize_msisdn(msisdn)
        try:
            with connection.cursor() as cursor:
                # cursor.callproc('get_yesterday_leaderboard')
                cursor.callproc('get_yesterday_quiz_leaderboard', [sdate, msisdn])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)

class GetUserDailyQuizExceptWordlyLeaderboardData(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        sdate = request.query_params.get('date')
        msisdn = request.GET.get("msisdn", "").strip()
        if not sdate:
            sdate = date.today()
        if msisdn:
            msisdn = normalize_msisdn(msisdn)
        try:
            with connection.cursor() as cursor:
                # cursor.callproc('get_yesterday_leaderboard')
                cursor.callproc('get_yesterday_wordly_leaderboard', [sdate, msisdn])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class WeeklyWinnerByUserNDataAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        # start_date = request.query_params.get('sdate')
        # end_date = request.query_params.get('edate')
        msisdn = request.GET.get("msisdn", "").strip()
        try:
            event_id = int(request.GET.get('event_id', 0))
        except ValueError:
            event_id = 0

        try:
            portal_id = int(request.GET.get('portal_id', 0))
        except ValueError:
            portal_id = 0

        start_date, end_date = calculate_weekly_dates()

        print(f"Date Range: {start_date} to {end_date}")
        data = {}
        try:
            filters = {
                "created_at__date__gt": end_date
            }
            if event_id != 0:
                filters["event_id"] = event_id

            if portal_id != 0:
               filters["portal_id"] = portal_id

            if msisdn:
                filters["msisdn"] = normalize_msisdn(msisdn)

            players = WeeklyWinnerHistoryTemp.objects.filter(**filters).values()
            if not players.exists():
                return JsonResponse({"message": "No records found"}, status=200)
            data = list(players)
            return JsonResponse(data, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


class UpdateCronSerialNoByEventListAPIView(APIView):
    """
    API to update serial_no for a list of events.
    If event_id is 151, loop through categories: easy, medium, hard.
    """

    EVENT_LIST = [34, 67, 75, 149, 150, 134, 151, 152, 153, 154, 155]
    CATEGORY_LIST = ['easy', 'medium', 'hard']

    def update_serials(self, qs):
        """Helper to update serial_no in bulk"""
        winners = qs.order_by('-right_count', 'time_taken', 'created_at')
        for index, winner in enumerate(winners, start=1):
            winner.serial_no = index
        DailyWinnerHistoryTemp.objects.bulk_update(winners, ['serial_no'])
        return winners.count()

    def post(self, request, *args, **kwargs):
        yesterday = request.data.get('date')
        if not yesterday:
            yesterday = date.today() - timedelta(days=1)

        summary = []

        try:
            for event_id in self.EVENT_LIST:

                if event_id == 151:  # loop by categories
                    for category in self.CATEGORY_LIST:
                        qs = DailyWinnerHistoryTemp.objects.filter(
                            event_id=event_id,
                            date=yesterday,
                            status=1,
                            category=category
                        )
                        with transaction.atomic():
                            count = self.update_serials(qs)

                        summary.append({
                            "event_id": event_id,
                            "category": category,
                            "serial_updated": count
                        })
                else:  # other events
                    qs = DailyWinnerHistoryTemp.objects.filter(
                        event_id=event_id,
                        date=yesterday,
                        status=1
                    )
                    with transaction.atomic():
                        count = self.update_serials(qs)

                    summary.append({
                        "event_id": event_id,
                        "serial_updated": count
                    })

            return JsonResponse({
                "success": True,
                "date": str(yesterday),
                "message": "Serial numbers updated successfully",
                "summary": summary
            }, status=200)

        except Exception as e:
            return JsonResponse({
                "success": False,
                "error": str(e)
            }, status=500)

class UpdateCronWeeklySerialNoByEventListAPIView(APIView):
    """
    API to update weekly serial_no for all events.
    If event_id is 151, serial_no is updated category-wise: easy, medium, hard.
    """

    EVENT_LIST = [34, 75, 149, 150, 134, 67, 151]
    CATEGORY_LIST = ['easy', 'medium', 'hard']

    def update_serials(self, qs, order_by_fields=None):
        """Helper to update serial_no in bulk"""
        if order_by_fields is None:
            order_by_fields = ['-right_count', 'time_taken', 'created_at']
        winners = qs.order_by(*order_by_fields)
        for index, winner in enumerate(winners, start=1):
            winner.serial_no = index
        WeeklyWinnerHistoryTemp.objects.bulk_update(winners, ['serial_no'])
        return winners.count()

    def post(self, request, *args, **kwargs):
        global start_date, end_date
        start_date, end_date = calculate_weekly_dates()
        summary = []

        try:
            for event_id in self.EVENT_LIST:
                if event_id == 151:  # loop by category
                    for category in self.CATEGORY_LIST:
                        qs = WeeklyWinnerHistoryTemp.objects.filter(
                            event_id=event_id,
                            week_start_date=start_date,
                            week_end_date=end_date,
                            status=1,
                            category=category
                        )
                        with transaction.atomic():
                            count = self.update_serials(qs)

                        summary.append({
                            "event_id": event_id,
                            "category": category,
                            "serial_updated": count
                        })
                else:  # other events
                    qs = WeeklyWinnerHistoryTemp.objects.filter(
                        event_id=event_id,
                        week_start_date=start_date,
                        week_end_date=end_date,
                        status=1
                    )
                    with transaction.atomic():
                        count = self.update_serials(qs)

                    summary.append({
                        "event_id": event_id,
                        "serial_updated": count
                    })

            return JsonResponse({
                "success": True,
                "week_start_date": str(start_date),
                "week_end_date": str(end_date),
                "message": "Weekly serial numbers updated successfully",
                "summary": summary
            }, status=200)

        except Exception as e:
            return JsonResponse({
                "success": False,
                "error": str(e)
            }, status=500)


class UpdateCronWeeklySudokuSerialNoByEventListAPIView(APIView):
    """
    API to update weekly serial_no for all events.
    If event_id is 151, serial_no is updated category-wise: easy, medium, hard.
    """

    EVENT_LIST = [152, 153, 154, 155]

    def update_serials(self, qs, order_by_fields=None):
        """Helper to update serial_no in bulk"""
        if order_by_fields is None:
            order_by_fields = ['-right_count', 'time_taken', 'created_at']
        winners = qs.order_by(*order_by_fields)
        for index, winner in enumerate(winners, start=1):
            winner.serial_no = index
        WeeklyWinnerHistoryTemp.objects.bulk_update(winners, ['serial_no'])
        return winners.count()

    def post(self, request, *args, **kwargs):
        global start_date, end_date
        start_date, end_date = calculate_sudoku_weekly_dates()
        summary = []

        try:
            for event_id in self.EVENT_LIST:
                    qs = WeeklyWinnerHistoryTemp.objects.filter(
                        event_id=event_id,
                        week_start_date=start_date,
                        week_end_date=end_date,
                        status=1
                    )
                    with transaction.atomic():
                        count = self.update_serials(qs)

                    summary.append({
                        "event_id": event_id,
                        "serial_updated": count
                    })

            return JsonResponse({
                "success": True,
                "week_start_date": str(start_date),
                "week_end_date": str(end_date),
                "message": "Weekly serial numbers updated successfully",
                "summary": summary
            }, status=200)

        except Exception as e:
            return JsonResponse({
                "success": False,
                "error": str(e)
            }, status=500)


class GetReferralCashbackDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        sdate = request.query_params.get('sdate')
        edate = request.query_params.get('edate')
        portal = request.query_params.get('portal')

        if not portal:
            portal = 15

        today = date.today()

        try:
            sdate = datetime.datetime.strptime(sdate, '%Y-%m-%d').date() if sdate else today
            edate = datetime.datetime.strptime(edate, '%Y-%m-%d').date() if edate else today
        except ValueError:
            return Response(
                {"error": "Invalid date format. Use YYYY-MM-DD"},
                status=400
            )

        cashback_amount = 10
        week_window_limit = 10
        try:
            with connection.cursor() as cursor:
                cursor.callproc('getm_referral_cashback_report', [portal, cashback_amount, week_window_limit ])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            if sdate and edate:
                filtered_data = []

                for row in data:
                    dates_to_check = [
                        row.get('initial_subscription_date'),
                        row.get('first_renewal_date'),
                        row.get('second_renewal_date'),
                    ]

                    # Keep row if ANY date is in range
                    for d in dates_to_check:
                        if d and sdate <= d <= edate:
                            filtered_data.append(row)
                            break

                data = filtered_data

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class GetRevenueVerifyDetailsDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        sdate = request.query_params.get('sdate')
        edate = request.query_params.get('edate')
        portal = request.query_params.get('portal')

        if not portal:
            portal = 15

        yesterday = date.today() - timedelta(days=1)

        try:
            sdate = datetime.datetime.strptime(sdate, '%Y-%m-%d').date() if sdate else yesterday
            edate = datetime.datetime.strptime(edate, '%Y-%m-%d').date() if edate else yesterday
        except ValueError:
            return Response(
                {"error": "Invalid date format. Use YYYY-MM-DD"},
                status=400
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('getm_revenue_verify_details_by_date', [sdate, edate, portal])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class GetRevenueEmailDataAPIView(APIView):
    def get(self, request, *args, **kwargs):
        sdate = request.query_params.get('sdate')
        # edate = request.query_params.get('edate')
        portal = request.query_params.get('portal')

        if not portal:
            portal = 15

        yesterday = date.today() - timedelta(days=1)

        try:
            sdate = datetime.datetime.strptime(sdate, '%Y-%m-%d').date() if sdate else yesterday
            # edate = datetime.datetime.strptime(edate, '%Y-%m-%d').date() if edate else yesterday
        except ValueError:
            return Response(
                {"error": "Invalid date format. Use YYYY-MM-DD"},
                status=400
            )

        try:
            with connection.cursor() as cursor:
                cursor.callproc('get_renew_rev_email_by_date_portal', [sdate, portal])
                results = cursor.fetchall()

                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)



class GetUserWiseDailyAndWeeklyWinAmountDataAPIView(APIView):

    def get_total_win_amount(self, msisdn, filters, weekly_filters):

        # DAILY
        daily_qs = DailyWinnerHistoryTemp.objects.filter(**filters).annotate(
            rank=Window(
                expression=RowNumber(),
                partition_by=[F('event_id')],
                order_by=[F('right_count').desc(), F('time_taken').asc()]
            )
        ).filter(
            rank__lte=50,
            msisdn=msisdn
        ).annotate(
            win_amount=Value(10, output_field=IntegerField())
        )

        # WEEKLY
        weekly_qs = WeeklyWinnerHistoryTemp.objects.filter(**weekly_filters).annotate(
            rank=Window(
                expression=RowNumber(),
                partition_by=[F('event_id')],
                order_by=[F('right_count').desc(), F('time_taken').asc()]
            )
        ).filter(
            rank__lte=10,
            msisdn=msisdn
        ).annotate(
            win_amount=Case(
                When(event_id__in=[75, 149], then=Value(30)),
                # When(event_id=150, then=Value(30)),
                # When(event_id__in=[34, 75, 149], then=Value(50)),
                default=Value(0),
                output_field=IntegerField()
            )
        )

        daily_total = daily_qs.aggregate(total=Sum('win_amount'))['total'] or 0
        weekly_total = weekly_qs.aggregate(total=Sum('win_amount'))['total'] or 0

        # print("MSISDN:", msisdn)
        # print("Filters:", filters)
        # print("Weekly filters:", weekly_filters)
        # print("Daily count:", DailyWinnerHistoryTemp.objects.filter(**filters).count())
        # print("Weekly count:", WeeklyWinnerHistoryTemp.objects.filter(**weekly_filters).count())

        return {
            "daily_total": daily_total,
            "weekly_total": weekly_total,
            "grand_total": daily_total + weekly_total
        }

    def get(self, request, *args, **kwargs):

        msisdn = request.GET.get("msisdn", "").strip()
        # isDisburse = request.GET.get("isDisburse", "1")
        # isDisburse = True if isDisburse == "1" else False

        now = datetime.datetime.now()
        weekday = now.weekday()
        hour = now.hour

        if (weekday == 6 and hour >= 12) or (weekday in [0, 1, 2]):
            # Sunday after 12 PM OR Monday–Wednesday
            isDisburse = True
        else:
            isDisburse = False

        # today = datetime.datetime.now().weekday()
        # # Monday = 0 ... Sunday = 6
        # isDisburse = True if today in [6, 0, 1, 2] else False  # Sunday, Monday, Tuesday, Wednesday

        if msisdn:
            msisdn = normalize_msisdn(msisdn)

        start_date, end_date = calculate_current_week_dates()
        prev_start_date, prev_end_date = calculate_weekly_dates()

        try:
            if isDisburse:
                filters = {
                    "date__range": (start_date, end_date),
                    "event_id__in": [34, 75, 149, 150]
                }

                weekly_filters = {
                    "week_start_date__range": (start_date, start_date),
                    "event_id__in": [34, 75, 149, 150]
                }
            else:
                filters = {
                    "date__range": (prev_start_date, end_date),
                    "event_id__in": [34, 75, 149, 150]
                }

                weekly_filters = {
                    "week_start_date__range": (prev_start_date, start_date),
                    "event_id__in": [34, 75, 149, 150]
                }

            # # DAILY → Top 50 per event
            # daily_qs = DailyWinnerHistoryTemp.objects.filter(**filters).annotate(
            #     rank=Window(
            #         expression=RowNumber(),
            #         partition_by=[F('event_id')],
            #         order_by=[F('right_count').desc(), F('time_taken').asc()]
            #     )
            # ).filter(rank__lte=50)
            #
            # #  WEEKLY → Top 10 per event
            # weekly_qs = WeeklyWinnerHistoryTemp.objects.filter(**weekly_filters).annotate(
            #     rank=Window(
            #         expression=RowNumber(),
            #         partition_by=[F('event_id')],
            #         order_by=[F('right_count').desc(), F('time_taken').asc()]
            #     )
            # ).filter(rank__lte=10)

            #  Calculate total win (only if msisdn provided)
            total_win = {}
            if msisdn:
                total_win = self.get_total_win_amount(msisdn, filters, weekly_filters)

            return JsonResponse({
                # "daily": list(daily_qs.values()),
                # "weekly": list(weekly_qs.values()),
                "summary": total_win
            }, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)



class GetUserWiseWordlyDailyAndWeeklyWinAmountDataAPIView(APIView):

    def get_total_win_amount(self, msisdn, filters, sudoku_filters, weekly_filters, category_filter):

        # =====================================================
        # NORMAL DAILY EVENTS
        # =====================================================
        normal_daily_qs = (
            DailyWinnerHistoryTemp.objects
            .filter(**filters)
            .exclude(event_id__in=[152, 153, 154, 155])
            .filter(category_filter)
            .annotate(
                rank=Window(
                    expression=RowNumber(),
                    partition_by=[F('event_id')],
                    order_by=[F('right_count').desc(), F('time_taken').asc()]
                )
            )
            .annotate(
                max_rank=Case(
                    When(event_id=67, then=Value(60)),
                    When(event_id=134, then=Value(30)),
                    When(Q(event_id=151) & Q(category='easy'), then=Value(10)),
                    When(Q(event_id=151) & Q(category='medium'), then=Value(10)),
                    When(Q(event_id=151) & Q(category='hard'), then=Value(10)),
                    default=Value(0),
                    output_field=IntegerField()
                )
            )
            .filter(
                rank__lte=F('max_rank'),
                msisdn=msisdn
            )
            .annotate(
                win_amount=Case(

                    # EVENT 67, 134
                    When(
                        Q(event_id__in=[67, 134]),
                        then=Value(10)
                    ),

                    # EVENT 151
                    When(
                        Q(event_id=151) & Q(category='easy'),
                        then=Value(10)
                    ),
                    When(
                        Q(event_id=151) & Q(category='medium'),
                        then=Value(15)
                    ),
                    When(
                        Q(event_id=151) & Q(category='hard'),
                        then=Value(20)
                    ),

                    default=Value(0),
                    output_field=IntegerField()
                )
            )
        )

        # =====================================================
        # SUDOKU DAILY EVENTS
        # APPLY sudoku_filters HERE
        # =====================================================
        sudoku_daily_qs = (
            DailyWinnerHistoryTemp.objects
            .filter(**sudoku_filters)
            .filter(event_id__in=[152, 153, 154, 155])
            .filter(category_filter)
            .annotate(
                rank=Window(
                    expression=RowNumber(),
                    partition_by=[F('event_id')],
                    order_by=[F('right_count').desc(), F('time_taken').asc()]
                )
            )
            .annotate(
                max_rank=Case(
                    When(event_id=152, then=Value(25)),
                    When(event_id=153, then=Value(25)),
                    When(event_id=154, then=Value(25)),
                    When(event_id=155, then=Value(30)),
                    default=Value(0),
                    output_field=IntegerField()
                )
            )
            .filter(
                rank__lte=F('max_rank'),
                msisdn=msisdn
            )
            .annotate(
                win_amount=Case(

                    # =====================
                    # EVENT 152
                    # =====================
                    When(
                        Q(event_id=152),
                        then=Value(10)
                    ),

                    # =====================
                    # EVENT 153
                    # =====================
                    When(
                        Q(event_id=153) & Q(rank__lte=2),
                        then=Value(15)
                    ),
                    When(
                        Q(event_id=153) & Q(rank__gte=3) & Q(rank__lte=5),
                        then=Value(12)
                    ),
                    When(
                        Q(event_id=153) & Q(rank__gte=6) & Q(rank__lte=25),
                        then=Value(10)
                    ),

                    # =====================
                    # EVENT 154
                    # =====================
                    When(
                        Q(event_id=154) & Q(rank__lte=5),
                        then=Value(15)
                    ),
                    When(
                        Q(event_id=154) & Q(rank__gte=6) & Q(rank__lte=25),
                        then=Value(10)
                    ),

                    # =====================
                    # EVENT 155
                    # =====================
                    When(
                        Q(event_id=155) & Q(rank__lte=3),
                        then=Value(20)
                    ),
                    When(
                        Q(event_id=155) & Q(rank__gte=4) & Q(rank__lte=5),
                        then=Value(15)
                    ),
                    When(
                        Q(event_id=155) & Q(rank__gte=6) & Q(rank__lte=30),
                        then=Value(10)
                    ),

                    default=Value(0),
                    output_field=IntegerField()
                )
            )
        )

        # =====================================================
        # WEEKLY
        # =====================================================
        weekly_qs = (
            WeeklyWinnerHistoryTemp.objects
            .filter(**weekly_filters)
            .filter(category_filter)
            .annotate(
                rank=Window(
                    expression=RowNumber(),
                    partition_by=[F('event_id')],
                    order_by=[F('right_count').desc(), F('time_taken').asc()]
                )
            )
            .annotate(
                max_rank=Case(
                    When(event_id=134, then=Value(10)),
                    # When(event_id=67, then=Value(10)),
                    default=Value(0),
                    output_field=IntegerField()
                )
            )
            .filter(
                rank__lte=F('max_rank'),
                msisdn=msisdn
            )
            .annotate(
                win_amount=Case(
                    When(event_id=134, then=Value(25)),
                    # When(event_id=67, then=Value(30)),
                    default=Value(0),
                    output_field=IntegerField()
                )
            )
        )

        # =====================================================
        # TOTALS
        # =====================================================
        normal_daily_total = normal_daily_qs.aggregate(
            total=Sum('win_amount')
        )['total'] or 0

        sudoku_daily_total = sudoku_daily_qs.aggregate(
            total=Sum('win_amount')
        )['total'] or 0

        weekly_total = weekly_qs.aggregate(
            total=Sum('win_amount')
        )['total'] or 0

        daily_total = normal_daily_total + sudoku_daily_total

        return {
            "daily_total": daily_total,
            "weekly_total": weekly_total,
            "grand_total": daily_total + weekly_total
        }

    def get(self, request, *args, **kwargs):

        msisdn = request.GET.get("msisdn", "").strip()

        now = datetime.datetime.now()
        weekday = now.weekday()
        hour = now.hour

        # Sunday after 12 PM OR Monday–Wednesday
        if (weekday == 6 and hour >= 12) or (weekday in [0, 1, 2]):
            isDisburse = True
        else:
            isDisburse = False

        if msisdn:
            msisdn = normalize_msisdn(msisdn)

        start_date, end_date = calculate_current_week_dates()
        prev_start_date, prev_end_date = calculate_weekly_dates()

        sudoku_start_date, sudoku_end_date = calculate_sudoku_weekly_dates()
        prev_sudoku_start_date, prev_sudoku_end_date = calculate_prev_sudoku_weekly_dates()

        try:

            if isDisburse:

                filters = {
                    "date__range": (start_date, end_date),
                    "event_id__in": [67, 134, 151]
                }

                sudoku_filters = {
                    "date__range": (sudoku_start_date, sudoku_end_date),
                    "event_id__in": [152, 153, 154, 155]
                }

                weekly_filters = {
                    "week_start_date__range": (start_date, start_date),
                    "event_id__in": [67, 134]
                }

            else:

                filters = {
                    "date__range": (prev_start_date, end_date),
                    "event_id__in": [67, 134, 151]
                }

                sudoku_filters = {
                    "date__range": (prev_sudoku_start_date, sudoku_end_date),
                    "event_id__in": [152, 153, 154, 155]
                }

                weekly_filters = {
                    "week_start_date__range": (prev_start_date, start_date),
                    "event_id__in": [67, 134]
                }

            category_filter = (
                Q(category__isnull=True) |
                Q(category__in=['easy', 'medium', 'hard'])
            )

            total_win = {}

            if msisdn:
                total_win = self.get_total_win_amount(
                    msisdn,
                    filters,
                    sudoku_filters,
                    weekly_filters,
                    category_filter
                )

            return JsonResponse({
                "summary": total_win
            }, safe=False)

        except Exception as e:
            return JsonResponse(
                {"error": str(e)},
                status=500
            )

class GetUserWiseWordlyDailyAndWeeklyWinAmountDataAPIView_Old(APIView):

    def get_total_win_amount(self, msisdn, filters, weekly_filters, category_filter):

        # DAILY
        daily_qs = DailyWinnerHistoryTemp.objects.filter(**filters).filter(category_filter).annotate(
            rank=Window(
                expression=RowNumber(),
                partition_by=[F('event_id')],
                order_by=[F('right_count').desc(), F('time_taken').asc()]
            )
        ).filter(
            rank__lte=60,
            msisdn=msisdn
        ).annotate(
            win_amount=Value(10, output_field=IntegerField())
        )

        # WEEKLY
        weekly_qs = WeeklyWinnerHistoryTemp.objects.filter(**weekly_filters).filter(category_filter).annotate(
            rank=Window(
                expression=RowNumber(),
                partition_by=[F('event_id')],
                order_by=[F('right_count').desc(), F('time_taken').asc()]
            )
        ).filter(
            rank__lte=10,
            msisdn=msisdn
        ).annotate(
            win_amount=Case(
                When(event_id=67, then=Value(30)),
                       When(event_id=134, then=Value(25)),
                # When(Q(event_id=151) & Q(category='easy'), then=Value(25)),
                # When(Q(event_id=151) & Q(category='easy'), then=Value(30)),
                # When(Q(event_id=151) & Q(category='medium'), then=Value(30)),
                # When(Q(event_id=151) & Q(category='hard'), then=Value(30)),
                # When(event_id=152, then=Value(30)),
                # When(event_id=153, then=Value(30)),
                # When(event_id=154, then=Value(30)),
                # When(event_id=155, then=Value(30)),
                default=Value(0),
                output_field=IntegerField()
            )
        )



        daily_total = daily_qs.aggregate(total=Sum('win_amount'))['total'] or 0
        weekly_total = weekly_qs.aggregate(total=Sum('win_amount'))['total'] or 0

        # print("MSISDN:", msisdn)
        # print("Filters:", filters)
        # print("Weekly filters:", weekly_filters)
        # print("Category filter:", category_filter)
        # print("Daily count:", DailyWinnerHistoryTemp.objects.filter(**filters).count())
        # print("Weekly count:", WeeklyWinnerHistoryTemp.objects.filter(**weekly_filters).count())

        return {
            "daily_total": daily_total,
            "weekly_total": weekly_total,
            "grand_total": daily_total + weekly_total
        }

    def get(self, request, *args, **kwargs):

        msisdn = request.GET.get("msisdn", "").strip()
        # isDisburse = request.GET.get("isDisburse", "1")
        # isDisburse = True if isDisburse == "1" else False

        now = datetime.datetime.now()
        weekday = now.weekday()
        hour = now.hour

        if (weekday == 6 and hour >= 12) or (weekday in [0, 1, 2]):
            # Sunday after 12 PM OR Monday–Wednesday
            isDisburse = True
        else:
            isDisburse = False

        # today = datetime.datetime.now().weekday()
        # # Monday = 0 ... Sunday = 6
        # isDisburse = True if today in [6, 0, 1, 2] else False  # Sunday, Monday, Tuesday, Wednesday

        if msisdn:
            msisdn = normalize_msisdn(msisdn)

        start_date, end_date = calculate_current_week_dates()
        prev_start_date, prev_end_date = calculate_weekly_dates()

        sudoku_start_date, sudoku_end_date = calculate_sudoku_weekly_dates()
        prev_sudoku_start_date, prev_sudoku_end_date = calculate_prev_sudoku_weekly_dates()

        # print("sudoku_start_date", sudoku_start_date)
        # print("sudoku_end_date", sudoku_end_date)
        # print("prev_sudoku_start_date", prev_sudoku_start_date)
        # print("prev_sudoku_end_date", prev_sudoku_end_date)

        try:

            if isDisburse:
                filters = {
                    "date__range": (start_date, end_date),
                    "event_id__in": [67, 134, 151, 152, 153, 154, 155]
                }

                weekly_filters = {
                    "week_start_date__range": (start_date, start_date),
                    "event_id__in": [67, 134, 151, 152, 153, 154, 155]
                }
            else:
                filters = {
                    "date__range": (prev_start_date, end_date),
                    "event_id__in": [67, 134, 151, 152, 153, 154, 155]
                }

                weekly_filters = {
                    "week_start_date__range": (prev_start_date, start_date),
                    "event_id__in": [67, 134, 151, 152, 153, 154, 155]
                }

            category_filter = Q(category__isnull=True) | Q(category__in=['easy', 'medium', 'hard'])

            #  Calculate total win (only if msisdn provided)
            total_win = {}
            if msisdn:
                total_win = self.get_total_win_amount(msisdn, filters, weekly_filters, category_filter)

            return JsonResponse({
                # "daily": list(daily_qs.values()),
                # "weekly": list(weekly_qs.values()),
                "summary": total_win
            }, safe=False)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

import re
from rest_framework.authtoken.admin import User
from apps.quizapp.models import ParticipantDetail
from django.db.models import Max

class GetPayerUserAPIView(APIView):
    def normalize_msisdn(self, msisdn: str) -> str:
        msisdn = re.sub(r"\D", "", msisdn)

        if msisdn.startswith("880"):
            msisdn = msisdn[3:]

        if msisdn.startswith("0"):
            msisdn = msisdn[1:]

        return msisdn

    def get(self, request, *args, **kwargs):

        # portal = request.data.get("portal", 0)
        # event_id = request.GET.get('event_id')
        msisdn = self.normalize_msisdn(request.GET.get("msisdn", "").strip())

        # safe portal conversion
        # try:
        #     portal = int(portal)
        # except (TypeError, ValueError):
        #     portal = 0

        try:
            user = User.objects.get(username=msisdn)
        except User.DoesNotExist:
            return Response(
                {
                    "status": False,
                    "message": "User not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        subscriptions = (
            Subscriptions.objects
            .filter(
                user=user,
                payer__isnull=False
                # status='SUCCEEDED'  # Uncomment if needed
            )
            .exclude(serviceType__isnull=True)
            .exclude(serviceType='')
            .exclude(payer='')
        )

        latest_ids = (
            subscriptions
            .values("serviceType")
            .annotate(latest_id=Max("id"))
            .values_list("latest_id", flat=True)
        )

        subscriptions = subscriptions.filter(id__in=latest_ids)

        data = []

        for sub in subscriptions:
            payer_msisdn =  self.normalize_msisdn(sub.payer)
            payer_user = User.objects.get(username=payer_msisdn)

            data.append({
                "service_type": sub.serviceType,
                "payer": sub.payer,
                "payer_msisdn": payer_msisdn,
                "subscription_id": sub.id,
                "payer_user": {
                    "id": payer_user.id,
                    "username": payer_user.username,
                    "first_name": payer_user.first_name,
                    "last_name": payer_user.last_name,
                    "email": payer_user.email,
                    "is_active": payer_user.is_active,
                } if payer_user else None
            })

        return Response(
            {
                "status": True,
                "msisdn": msisdn,
                "count": len(data),
                "subscriptions": data
            },
            status=status.HTTP_200_OK
        )

from django.db import transaction
from rest_framework.authtoken.models import Token
class UpdateLinkUserAPIView(APIView):
    def normalize_msisdn(self, msisdn: str) -> str:
        msisdn = re.sub(r"\D", "", msisdn)

        if msisdn.startswith("880"):
            msisdn = msisdn[3:]

        if msisdn.startswith("0"):
            msisdn = msisdn[1:]

        return msisdn

    @transaction.atomic
    def get(self, request, *args, **kwargs):

        # event_id = request.GET.get("event_id")

        old_msisdn = self.normalize_msisdn(
            request.GET.get("old_msisdn", "")
        )

        # payer = self.normalize_msisdn(
        #     request.GET.get("payer", "")
        # )

        new_msisdn = self.normalize_msisdn(
            request.GET.get("new_msisdn", "")
        )

        profile_name = request.GET.get("profile_name", "")

        UserMigrationAudit.objects.create(
            old_msisdn=old_msisdn,
            new_msisdn=new_msisdn,
            profile_name=profile_name,
            action="REQUEST_RECEIVED",
            remarks="Migration request received.",
            created_by=request.user if request.user.is_authenticated else None,
        )


        if not old_msisdn.startswith("2"):
            UserMigrationAudit.objects.create(
                old_msisdn=old_msisdn,
                new_msisdn=new_msisdn,
                profile_name=profile_name,
                action="SKIPPED",
                remarks="Old MSISDN does not start with 2.",
                created_by=request.user if request.user.is_authenticated else None,
            )
            return Response(
                {
                    "status": True,
                    "message": "MSISDN does not start with 2. No update required."
                },
                status=status.HTTP_200_OK
            )

        if old_msisdn == new_msisdn:
            return Response(
                {
                    "status": True,
                    "message": "Old and new MSISDN are the same. No update required."
                },
                status=status.HTTP_200_OK
            )

        old_user = User.objects.filter(username=old_msisdn).first()

        if not old_user:
            return Response(
                {
                    "status": False,
                    "message": "Old user not found."
                },
                status=404
            )

        new_user = User.objects.filter(username=new_msisdn).first()



        # ----------------------------------------------------
        # Case 1 : New user does not exist
        # ----------------------------------------------------
        if new_user is None:
            old_user.username = new_msisdn
            if profile_name:
                old_user.last_name = profile_name
                old_user.save(update_fields=["username", "last_name"])
            else:
                old_user.save(update_fields=["username"])

            UserMigrationAudit.objects.create(
                old_user=old_user,
                new_user=None,
                old_msisdn=old_msisdn,
                new_msisdn=new_msisdn,
                profile_name=profile_name,
                previous_profile_name=old_user.last_name,
                service_type="ALL",
                previous_subscription_user=old_msisdn,
                current_subscription_user=new_msisdn,
                payment_exists=False,
                action="RENAMED",
                remarks="Username updated because target user did not exist.",
                created_by=request.user if request.user.is_authenticated else None,
            )

            # ParticipantDetail.objects.filter(
            #     user=old_user
            # ).update(
            #     msisdn=new_msisdn
            # )   # if your model has msisdn field

            return Response({
                "status": True,
                "message": "MSISDN updated successfully."
            })

        # ----------------------------------------------------
        # Case 2 : New user already exists
        # ----------------------------------------------------

        old_token = Token.objects.filter(user=old_user).first()
        new_token = Token.objects.filter(user=new_user).first()

        if new_token:
            # Target user already has a token
            token_to_return = new_token

            UserMigrationAudit.objects.create(
                old_user=old_user,
                new_user=new_user,
                old_msisdn=old_msisdn,
                new_msisdn=new_msisdn,
                profile_name=profile_name,
                previous_profile_name=old_user.last_name,
                action="TOKEN_SKIPPED",
                remarks="Target user already has an authentication token.",
                payment_exists=False,
                previous_subscription_user=old_user.username,
                current_subscription_user=new_user.username,
                created_by=request.user if request.user.is_authenticated else None,
            )

        elif old_token:
            # Move old user's token to new user
            old_token.user = new_user
            old_token.save(update_fields=["user"])
            token_to_return = old_token

            UserMigrationAudit.objects.create(
                old_user=old_user,
                new_user=new_user,
                old_msisdn=old_msisdn,
                new_msisdn=new_msisdn,
                profile_name=profile_name,
                previous_profile_name=old_user.last_name,
                service_type="ALL",
                previous_subscription_user=old_user.username,
                current_subscription_user=new_user.username,
                payment_exists=False,
                action="TOKEN_MOVED",
                remarks="Authentication token transferred from old user to existing user.",
                created_by=request.user if request.user.is_authenticated else None,
            )

        else:
            # Neither user has a token, create one
            token_to_return, created = Token.objects.get_or_create(user=new_user)

            UserMigrationAudit.objects.create(
                old_user=old_user,
                new_user=new_user,
                old_msisdn=old_msisdn,
                new_msisdn=new_msisdn,
                profile_name=profile_name,
                previous_profile_name=old_user.last_name,
                service_type="ALL",
                previous_subscription_user=old_user.username,
                current_subscription_user=new_user.username,
                payment_exists=False,
                action="TOKEN_CREATED",
                remarks="Authentication token created for existing user.",
                created_by=request.user if request.user.is_authenticated else None,
            )

        subscriptions = (
            Subscriptions.objects
            .filter(user=old_user)
            .exclude(serviceType__isnull=True)
            .exclude(serviceType="")
        )

        updated = []
        skipped = []

        for sub in subscriptions:

            # print(sub)

            already_paid = Subscriptions.objects.filter(
                user=new_user,
                serviceType=sub.serviceType,
                paymentStatus="SUCCEEDED_PAYMENT"
            ).exists()

            if already_paid:
                skipped.append(sub.serviceType)

                UserMigrationAudit.objects.create(
                    old_user=old_user,
                    new_user=new_user,
                    old_msisdn=old_msisdn,
                    new_msisdn=new_msisdn,
                    profile_name=profile_name,
                    previous_profile_name=old_user.last_name,
                    subscription=sub,
                    service_type=sub.serviceType,
                    previous_subscription_user=old_user.username,
                    current_subscription_user=new_user.username,
                    payment_exists=True,
                    action="SKIPPED",
                    remarks="Target user already has a successful paid subscription for this service type.",
                    created_by=request.user if request.user.is_authenticated else None,
                )
                continue

            sub.user = new_user
            # sub.payer = payer
            sub.save(update_fields=["user"])
            # sub.save(update_fields=["user", "payer"])

            updated.append(sub.serviceType)

            UserMigrationAudit.objects.create(
                old_user=old_user,
                new_user=new_user,
                old_msisdn=old_msisdn,
                new_msisdn=new_msisdn,
                profile_name=profile_name,
                previous_profile_name=old_user.last_name,
                subscription=sub,
                service_type=sub.serviceType,
                previous_subscription_user=old_user.username,
                current_subscription_user=new_user.username,
                payment_exists=False,
                action="UPDATED",
                remarks="Subscription ownership transferred.",
                created_by=request.user if request.user.is_authenticated else None,
            )

        UserMigrationAudit.objects.create(
            old_user=old_user,
            new_user=new_user,
            old_msisdn=old_msisdn,
            new_msisdn=new_msisdn,
            profile_name=profile_name,
            previous_profile_name=old_user.last_name,
            action="MIGRATION_COMPLETED",
            remarks=f"Updated={len(updated)}, Skipped={len(skipped)}",
            previous_subscription_user=old_msisdn,
            current_subscription_user=new_msisdn,
            payment_exists=False,
            created_by=request.user if request.user.is_authenticated else None,
        )

        return Response({
            "status": True,
            "new_token": token_to_return.key if token_to_return else None,
            "updated_service_types": updated,
            "skipped_service_types": skipped
        })