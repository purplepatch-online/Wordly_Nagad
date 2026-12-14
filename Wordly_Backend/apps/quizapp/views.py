# from multiprocessing import connection
from django.db import connection
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import redirect, render
from django.views.generic.edit import FormView
from rest_framework import status
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from helpers.views import result_all_to_object
from .forms import ParticipantDetailForm
from .models import ParticipantDetail, PromoCode, SpecialPromoCode
from django.views.generic import DetailView, ListView
from django.core.exceptions import ValidationError

from django.views.generic import CreateView, DetailView
from django.urls import reverse_lazy
from .models import ParticipantDetail

from django.views.generic import CreateView, DetailView
from django.urls import reverse_lazy
from .models import ParticipantDetail
from .serializers import SpecialPromoCodeSerializer
from ..cms.decorators import AllowedUsersMixin
from ..cms_users.views import User

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import connection
from rest_framework.exceptions import ValidationError
from datetime import datetime, timedelta
from django.utils.timezone import now, timedelta


class ParticipantDetailCreateView(CreateView):
    model = ParticipantDetail
    fields = ['name', 'avatar_id', 'avatar_img']
    template_name = 'quizapp/player_create.html'
    success_url = reverse_lazy('participant-detail')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class ParticipantListView(ListView):
    model = ParticipantDetail
    template_name = 'quizapp/participant_list.html'
    context_object_name = 'participant_list'


class promoList(LoginRequiredMixin, PermissionRequiredMixin, AllowedUsersMixin, ListView):
    permission_required = 'cms.view_promocode'
    model = PromoCode
    template_name = 'quizapp/promoList.html'
    context_object_name = 'promocode'
    queryset = PromoCode.objects.all()


class QuizPlaySummeryUpdate(APIView):
    permission_classes = ()
    authentication_classes = ()

    def get(self, request):
        query = """
        SELECT qp.`msisdn`, qp.`event_id`, wh.`payer`, wh.`paymentStatus`, s.`serviceType`, wh.`amount`
        FROM `quizapp_quizplaysummery` AS qp
        JOIN `auth_user` AS u ON u.username = qp.msisdn
        JOIN `subscription_subscriptions` AS s ON u.id = s.user_id
        JOIN `webhook_webhook` AS wh ON wh.`subscriptionRequestId` = s.`subscriptionRequestId`
        WHERE `date` = '2024-11-14'
        AND s.status = 'SUCCEEDED'
        AND (
            (qp.event_id = 34 AND s.serviceType = 'Daily') OR
            (qp.event_id = 75 AND s.serviceType = 'Sports') OR
            (qp.event_id = 149 AND s.serviceType = 'BCS') OR
            (qp.event_id = 150 AND s.serviceType = 'Tournament')
        )
        AND '2024-11-14' BETWEEN wh.dueDate AND wh.nextPaymentDate
        AND wh.`paymentStatus` = 'SUCCEEDED_PAYMENT'
        """
        data = None
        with connection.cursor() as cursor:
            cursor.execute(query)
            data = result_all_to_object(cursor)

        return Response(data)


class ProfileSummeryAPIOne(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        portal_id = request.query_params.get('portal')
        msisdn = request.user.username

        if not portal_id:
            raise ValidationError({'error': 'Portal ID is required as a query parameter.'})

        # Calculate start_date as last week's Thursday and end_date as this week's Wednesday
        today = datetime.now()
        days_since_thursday = (today.weekday() - 3) % 7  # Calculate distance to last Thursday
        last_thursday = today - timedelta(days=days_since_thursday + 7)  # Last week's Thursday
        this_wednesday = last_thursday + timedelta(days=6)  # This week's Wednesday

        start_date = last_thursday.strftime('%Y-%m-%d')
        end_date = this_wednesday.strftime('%Y-%m-%d')

        # SQL query to fetch profile summary data
        query = """
        SELECT 
            COUNT(DISTINCT DATE(qps.`date`)) AS TotalPlayedRound,
            COALESCE(dws.entry_count, 0) / 7 * 100 AS DailyWinningRate,  
            COALESCE(dws.winAmount, 0) AS TotalWinAmount,
            SUM(qps.right_count) / COUNT(*) AS AverageQuizScore
        FROM 
            quizapp_quizplaysummery AS qps
        LEFT JOIN 
            report_dailywinnersummery AS dws 
            ON dws.msisdn = qps.msisdn
        WHERE 
            qps.msisdn = %s 
            AND qps.date BETWEEN %s AND %s 
            AND qps.portal_id = %s
            and qps.event_id = 34
        GROUP BY 
            qps.msisdn, dws.entry_count, dws.winAmount;
        """

        # Execute query
        with connection.cursor() as cursor:
            cursor.execute(query, [msisdn, start_date, end_date, portal_id])
            result = cursor.fetchall()

        # If no results, return default values
        if not result:
            return Response({
                'CompletedQuiz': 0,
                'DailyWinningRate': 0.0,
                'TotalWinAmount': 0,
                'AverageQuizScore': 0.0
            })

        row = result[0]

        response_data = {
            'CompletedQuiz': row[0],
            'DailyWinningRate': row[1] if row[1] is not None else 0.0,
            'TotalWinAmount': row[2] if row[2] is not None else 0,
            'AverageQuizScore': row[3] if row[3] is not None else 0.0
        }

        return Response(response_data)


class ProfileSummeryAPITWO(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        company_id = request.query_params.get('portal')
        username = request.user.username

        if not company_id:
            raise ValidationError({'error': 'Portal ID is required as a query parameter.'})

        # Query to fetch data
        query = """
        SELECT 
            COUNT(DISTINCT DATE(qps.`date`)) AS TotalPlayedRound,
            COALESCE(dws.entry_count, 0) / 7 * 100 AS DailyWinningRate,  
            COALESCE(dws.winAmount, 0) AS TotalWinAmount,
            SUM(qps.right_count) / COUNT(*) AS AverageQuizScore
        FROM 
            quizapp_quizplaysummery AS qps
        LEFT JOIN 
            report_dailywinnersummery AS dws 
            ON dws.msisdn = qps.msisdn
        WHERE 
            qps.msisdn = %s 
            AND qps.date BETWEEN %s AND %s 
            AND qps.portal_id = %s
            AND qps.event_id IN %s  -- Use IN for multiple event IDs
        GROUP BY 
            qps.msisdn, dws.entry_count, dws.winAmount;
        """

        # Execute the query
        with connection.cursor() as cursor:
            cursor.execute(query, [username, company_id])
            rows = cursor.fetchall()

        # Define response structure
        result = [
            {
                "serviceType": row[0],
                "amount": row[1],
                "paymentDate": row[2],
                "duration": row[3],
            }
            for row in rows
        ]

        # Return response
        return Response(result, status=200)


class ProfileSummeryAPIOne(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        portal_id = request.query_params.get('portal')
        msisdn = request.user.username

        if not portal_id:
            raise ValidationError({'error': 'Portal ID is required as a query parameter.'})

        if portal_id not in ['15', '18']:
            return Response({'error': 'Invalid portal ID or no associated event IDs'}, status=400)

        with connection.cursor() as cursor:
            cursor.callproc('ProfileSummaryOneSP', [msisdn, int(portal_id)])
            result = cursor.fetchall()
            columns = [col[0] for col in cursor.description]

        data = [dict(zip(columns, row)) for row in result]

        if not data:
            return Response({
                'CompletedQuiz': 0,
                'DailyWinningRate': 0.0,
                'TotalWinAmount': 0,
                'AverageQuizScore': 0.0
            })

        mapped_data = {
            'CompletedQuiz': data[0].get('TotalPlayedRound', 0),
            'DailyWinningRate': data[0].get('DailyWinningRate', 0.0),
            'TotalWinAmount': data[0].get('TotalWinAmount', 0),
            'AverageQuizScore': data[0].get('AverageQuizScore', 0.0)
        }

        return Response(mapped_data)


class PaymentHistoryofUsers(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        portal_id = request.query_params.get('portal')
        msisdn = request.user.username

        if not portal_id:
            raise ValidationError({'error': 'Portal ID is required as a query parameter.'})

        if portal_id not in ['15', '18']:
            return Response({'error': 'Invalid portal ID or no associated event IDs'}, status=400)

        with connection.cursor() as cursor:
            cursor.callproc('PaymentHistoryOnMsisdnSP', [msisdn, int(portal_id)])
            result = cursor.fetchall()
            columns = [col[0] for col in cursor.description]

        data = [dict(zip(columns, row)) for row in result]

        if not data:
            return Response([], status=200)

        return Response(data, status=200)


class WeeklyRefHistoryAPI(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        company_id = request.query_params.get('portal')
        username = request.user.username

        if not company_id:
            raise ValidationError({'error': 'Portal ID is required as a query parameter.'})

        # Calculate sDate (last Thursday) and eDate (next Sunday)
        today = now().date()
        days_since_last_thursday = (today.weekday() - 3) % 7
        sDate = today - timedelta(days=days_since_last_thursday + 7)
        eDate = sDate + timedelta(days=6)

        # Execute raw SQL query
        query = """
            SELECT 
                CASE 
                    WHEN pd.`name` IS NULL OR pd.`name` = '' THEN 'NOT FOUND' 
                    ELSE pd.`name` 
                END AS playerName, 
                CASE 
                    WHEN pd.`avatar_img` IS NULL OR pd.`avatar_img` = '' THEN 'NOT FOUND' 
                    ELSE pd.`avatar_img` 
                END AS avatar_img, 
                pd.`avatar_id`, 
                rd.`created_at`, 
                rd.`point` AS referral_amount, 
                CASE 
                    WHEN rd.`point` > 0 THEN 'accepted' 
                    ELSE 'pending' 
                END AS referralStatus, 
                u2.`username` AS msisdn
            FROM 
                `quizapp_redeemdetails` AS rd
            JOIN 
                `auth_user` AS u ON u.`id` = rd.`referee_id`
            JOIN 
                `quizapp_participantdetail` AS pd ON pd.`user_id` = u.`id`
            LEFT JOIN 
                `auth_user` AS u2 ON u2.`id` = rd.`referral_user_id`
            WHERE 
                u.`username` = %s 
                AND rd.`point` > 0 
                AND pd.`company_id` = %s
                AND DATE(rd.created_at) BETWEEN %s AND %s
        """

        params = [username, company_id, sDate, eDate]
        with connection.cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()

        # Map rows to field names
        columns = [
            "playerName",
            "avatar_img",
            "avatar_id",
            "created_at",
            "referral_amount",
            "referralStatus",
            "msisdn"
        ]
        data = [dict(zip(columns, row)) for row in rows]

        # Calculate total referral amount
        total_referral_amount = sum(item['referral_amount'] for item in data)

        # Prepare final response
        response = {
            "total_referral_amount": total_referral_amount,
            "data": data
        }

        return Response(response)


class WeeklyRefRecordAPI(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        company_id = request.query_params.get('portal')
        username = request.user.username

        if not company_id:
            raise ValidationError({'error': 'Portal ID is required as a query parameter.'})

        # Date range for last Thursday to Wednesday (for total_referral_amount)
        today = now().date()
        days_since_last_thursday = (today.weekday() - 3) % 7  # 3 = Thursday (0=Monday)
        last_thursday = today - timedelta(days=days_since_last_thursday + 7)
        last_wednesday = last_thursday + timedelta(days=6)

        # Calculate total_referral_amount for last week
        total_referral_query = """
            SELECT SUM(rh.point) AS total_referral_amount
            FROM `quizapp_redeemdetails` AS rh
            JOIN `auth_user` au ON au.id=rh.`referee_id`
            WHERE 
            rh.portal_id = %s AND 
            au.`username` = %s
            AND DATE(rh.created_at) BETWEEN %s AND %s;
        """

        # total_referral_query = """
        #     SELECT SUM(rh.point) AS total_referral_amount
        #     FROM `quizapp_redeemdetails` AS rh
        #     WHERE
        #         rh.portal_id = %s
        #         AND rh.referee_username = %s
        #         AND DATE(rh.created_at) BETWEEN %s AND %s;
        # """


        total_referral_params = [company_id, username, last_thursday, last_wednesday]
        with connection.cursor() as cursor:
            cursor.execute(total_referral_query, total_referral_params)
            total_referral_result = cursor.fetchone()
        total_referral_amount = total_referral_result[0] if total_referral_result[0] is not None else 0

        # Fetch referral data from '2024-03-06' to today
        # referral_data_query = """
        #     SELECT
        #         CASE
        #             WHEN pd.name IS NULL OR pd.name = '' THEN 'NOT FOUND'
        #             ELSE pd.name
        #         END AS playerName,
        #         CASE
        #             WHEN pd.avatar_img IS NULL OR pd.avatar_img = '' THEN 'NOT FOUND'
        #             ELSE pd.avatar_img
        #         END AS avatar_img,
        #         CASE
        #             WHEN pd.avatar_id IS NULL THEN 'NOT FOUND'
        #             ELSE pd.avatar_id
        #         END AS avatar_id,
        #         rh.created_at,
        #         rh.amount AS referral_amount,
        #         CASE
        #             WHEN rh.amount > 0 THEN 'accepted'
        #             ELSE 'not accepted'
        #         END AS referralStatus,
        #         rh.referral_username AS msisdn
        #     FROM `report_referhistory` AS rh
        #     JOIN `quizapp_participantdetail` AS pd
        #         ON pd.user_id = rh.referral_user_id
        #     WHERE
        #         rh.portal_id = %s
        #         AND rh.referee_username = %s
        #         AND DATE(rh.created_at) BETWEEN %s AND %s
        #         AND pd.company_id = %s;
        # """
        #
        referral_data_query = """
            SELECT 
                CASE 
                    WHEN pd.name IS NULL OR pd.name = '' THEN 'NOT FOUND'
                    ELSE pd.name
                END AS playerName,
                CASE 
                    WHEN pd.avatar_img IS NULL OR pd.avatar_img = '' THEN 'NOT FOUND'
                    ELSE pd.avatar_img
                END AS avatar_img,
                CASE
                    WHEN pd.avatar_id IS NULL THEN 'NOT FOUND'
                    ELSE pd.avatar_id
                END AS avatar_id, 
                rh.created_at, 
                rh.point AS referral_amount, 
                CASE 
                    WHEN rh.point > 0 THEN 'accepted'
                    ELSE 'not accepted'
                END AS referralStatus,
                au.username AS msisdn
            FROM `quizapp_redeemdetails` AS rh
            JOIN `quizapp_participantdetail` AS pd 
                ON pd.user_id = rh.referral_user_id
                JOIN `auth_user` au ON au.id=rh.`referee_id`
            WHERE 
                rh.portal_id = %s
                AND au.`username` = %s
                AND DATE(rh.created_at) BETWEEN %s AND %s
                AND pd.company_id = %s;
        """


        referral_data_params = [company_id, username, '2024-03-06', today, company_id]
        with connection.cursor() as cursor:
            cursor.execute(referral_data_query, referral_data_params)
            rows = cursor.fetchall()

        # Map rows to field names
        columns = [
            "playerName",
            "avatar_img",
            "avatar_id",
            "created_at",
            "referral_amount",
            "referralStatus",
            "msisdn"
        ]
        referral_data = [dict(zip(columns, row)) for row in rows]

        # Prepare and return the response
        response = {
            "total_referral_amount": total_referral_amount,
            "data": referral_data
        }
        return Response(response)


class SpecialPromoCodeAPIView(APIView):
    permission_classes = ()
    authentication_classes = ()

    def get(self, request, format=None):
        id = self.request.query_params.get('id')
        promocodes = SpecialPromoCode.objects.filter(id=id).first()
        if not promocodes:
            return Response({})
        serializer = SpecialPromoCodeSerializer(promocodes, many=False)
        return Response(serializer.data)

    def post(self, request, format=None):
        serializer = SpecialPromoCodeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
