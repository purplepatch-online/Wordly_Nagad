from rest_framework import viewsets, request
# from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from api.participants.serializers import MemoryMatchParticipantSerializer
from apps.report.models import TenTkWinner, DailySummary
from apps.subscription.models import Subscriptions
from helpers.helper import get_profile_leaderboard, get_profile_winner, get_profile_winner_wordly, get_new_year_score
from quiz_project.authentication import ExpiringTokenAuthentication as TokenAuthentication
from .serializers import ParticipantProfileSerializer, PlayerProfileSerializer, ParticipantEventSerializer, \
    ParticipantProfileSerializerOnly, QuizPlaySummerySerializer

from apps.cms.models import *
from apps.quizapp.models import *
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError
from api.leaderboard.views import get_memorymatch_leaderboard
from api.constants import SUDOKU_EVENTS

class PlayingHistoryAPI(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, requests):
        portal = self.request.query_params.get('portal')
        event_id = self.request.query_params.get('event_id')
        if event_id and not event_id.isdigit():
            raise ValidationError({'event_id': 'Must be a numeric event ID.'})
        data = {}
        data['event_history'] = self.event_history()
        data['round_play'] = self.round_play(portal)
        event_id = self.request.query_params.get('event_id')
        data['memorymatch_history'] = self.memorymatch_history() if event_id in (None, '151') else []
        return Response(data)

    def event_history(self):
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        print(self.request.user.username, today)
        query = QuizPlaySummery.objects.filter(msisdn=self.request.user.username, date=today)
        event_id = self.request.query_params.get('event_id')
        if event_id:
            query = query.filter(event_id=event_id)
        data_event_history = list(query.values('event_id').annotate(Max('round_number')))
        print(data_event_history)
        return data_event_history

    def round_play(self, portal):
        print(self.request.user.username)
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        events = [67, 79, 34]

        # events = list(Rules.objects.filter(company_id=portal).values_list('id',flat=False))
        data = list(QuizPlaySummery.objects.filter(msisdn=self.request.user.username, date=today, event_id__in=events,
                                                   portal=portal)
                    .values('event_id')
                    .annotate(Max('round_number')))
        round = sum(c.get('round_number__max') for c in data)
        print('event_history', data)
        return {'portal': portal, 'round': round}
    
    def memorymatch_history(self):
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        query = QuizPlaySummery.objects.filter(msisdn=self.request.user.username, date=today, event_id=151)
        serializer = QuizPlaySummerySerializer(query, many=True)
        return serializer.data


class UserLeaderBoard(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get(self, requests):
        if self.request.query_params.get('scope') == 'rank':
            event_id = self.request.query_params.get('event_id', '')
            if not event_id.isdigit():
                raise ValidationError({'event_id': 'A numeric event ID is required.'})
            try:
                if event_id == '151':
                    return Response({'memorymatch_leaderboard': self.get_memory_match_leaderboard()})
                return Response({'leaderboard': get_profile_leaderboard(
                    self.request.user.username,
                    self.request.query_params.get('portal'), int(event_id),
                )})
            except Exception:
                import logging
                logging.getLogger(__name__).exception('Personal leaderboard lookup failed')
                return Response({'detail': 'Your rank is temporarily unavailable.'}, status=503)
        data = {}
        data['leaderboard'] = self.get_leaderboard()
        data['winner'] = self.get_winner()
        data['winner_wordly'] = self.get_winner_wordly()
        data['new_year_score'] = self.get_new_year_score()
        data['memorymatch_leaderboard'] = self.get_memory_match_leaderboard()
        return Response(data)

    def get_leaderboard(self):
        print(self.request.user.username)
        portal = self.request.query_params.get('portal')
        data = get_profile_leaderboard(self.request.user.username, portal)
        return data

    def get_winner(self):
        print(self.request.user.username)
        data = get_profile_winner(self.request.user.username)
        return data

    def get_winner_wordly(self):
        print(self.request.user.username)
        data = get_profile_winner_wordly(self.request.user.username)
        return data

    def get_new_year_score(self):
        print(self.request.user.username)
        data = get_new_year_score(self.request.user.username)
        return data
    
    def get_memory_match_leaderboard(self):
        print(self.request.user.username)
        event_id = self.request.query_params.get('event_id', 151)
        difficulty = self.request.query_params.get('difficulty', 'easy')
        msisdn = self.request.user.username
        print(f"event_id: {event_id}, difficulty: {difficulty}, msisdn: {msisdn}")
        result = get_memorymatch_leaderboard(event_id=event_id, difficulty=None, msisdn=msisdn)
        print(result)
        # data =list(result.values())
        data =list(result)
        return data

class ParticipantProfileViewSet(viewsets.ModelViewSet):
    queryset = ParticipantDetail.objects.all()
    serializer_class = ParticipantProfileSerializer

    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get_serializer_context(self):
        serializer_context = {
            'portal': self.request.query_params.get('portal'),
            'status': self.request.query_params.get('status'),
            'reference': self.request.query_params.get('reference'),
        }
        # print(serializer_context)
        return serializer_context

    def get_queryset(self):
        # print(self.request.user, self.request.data)

        company_id = self.request.query_params.get('portal')

        queryset = self.queryset.filter(user=self.request.user)

        if company_id:
            queryset = queryset.filter(company_id=company_id)
            if not queryset:
                ParticipantDetail.objects.create(user=self.request.user, company_id=company_id)
                queryset = ParticipantDetail.objects.filter(user=self.request.user, company_id=company_id)

        return queryset

    def create(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = ParticipantDetail.objects.filter(user=self.request.user).first()
        if not instance:
            instance = ParticipantDetail.objects.create(user=self.request.user)
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)


class ParticipantProfileViewSetOnly(viewsets.ModelViewSet):
    queryset = ParticipantDetail.objects.all()
    serializer_class = ParticipantProfileSerializerOnly

    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get_serializer_context(self):
        serializer_context = {
            'portal': self.request.query_params.get('portal'),
            'status': self.request.query_params.get('status'),
            'reference': self.request.query_params.get('reference'),
            'profile': self.request.query_params.get('profile'),
            'service_type': self.request.query_params.get('service_type'),
        }
        # print(serializer_context)
        return serializer_context

    def get_queryset(self):
        # print(self.request.user, self.request.data)

        company_id = self.request.query_params.get('portal')

        queryset = self.queryset.filter(user=self.request.user)

        if company_id:
            queryset = queryset.filter(company_id=company_id)
            if not queryset:
                ParticipantDetail.objects.create(user=self.request.user, company_id=company_id)
                queryset = ParticipantDetail.objects.filter(user=self.request.user, company_id=company_id)

        return queryset


class UpdatePushFlagAPIView(APIView):
    def post(self, request, *args, **kwargs):
        msisdn = request.data.get('msisdn')
        push_flag = request.data.get('pushFlag')
        model_type = request.data.get('modelType')

        if not msisdn or push_flag is None or not model_type:
            return Response(
                {"error": "Fields 'msisdn', 'pushFlag', and 'modelType' are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            if model_type == "TenTkWinner":
                instance = TenTkWinner.objects.get(msisdn=msisdn)
            elif model_type == "DailySummary":
                instance = DailySummary.objects.get(msisdn=msisdn)
            else:
                return Response(
                    {"error": "Invalid 'modelType'. Must be 'TenTkWinner' or 'DailySummary'."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Update the pushFlag field
            instance.pushFlag = push_flag
            instance.save()
            return Response(
                {"message": f"pushFlag updated to {push_flag} for msisdn {msisdn} in {model_type}."},
                status=status.HTTP_200_OK
            )
        except (TenTkWinner.DoesNotExist, DailySummary.DoesNotExist):
            return Response(
                {"error": f"No record found for msisdn {msisdn} in {model_type}."},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class PlayerProfileViewSet(viewsets.ModelViewSet):
    queryset = ParticipantDetail.objects.all()
    serializer_class = PlayerProfileSerializer

    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get_serializer_context(self):
        serializer_context = {
            'portal': self.request.query_params.get('portal'),
            'status': self.request.query_params.get('status'),
            'reference': self.request.query_params.get('reference'),
        }
        # print(serializer_context)
        return serializer_context

    def get_queryset(self):
        # print(self.request.user, self.request.data)

        company_id = self.request.query_params.get('portal')

        queryset = self.queryset.filter(user=self.request.user)

        if company_id:
            queryset = queryset.filter(company_id=company_id)
            if not queryset:
                ParticipantDetail.objects.create(user=self.request.user, company_id=company_id)
                queryset = ParticipantDetail.objects.filter(user=self.request.user, company_id=company_id)

        return queryset

    def create(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = ParticipantDetail.objects.filter(user=self.request.user).first()
        if not instance:
            instance = ParticipantDetail.objects.create(user=self.request.user)
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)


class EventHistoryViewSet(viewsets.ModelViewSet):
    queryset = ParticipantDetail.objects.all()
    serializer_class = ParticipantEventSerializer

    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    def get_serializer_context(self):
        serializer_context = {
            'portal': self.request.query_params.get('portal'),
            'status': self.request.query_params.get('status'),
            'reference': self.request.query_params.get('reference'),
        }
        # print(serializer_context)
        return serializer_context

    def get_queryset(self):
        print(self.request.user, self.request.data)

        company_id = self.request.query_params.get('portal')

        queryset = self.queryset.filter(user=self.request.user)

        if company_id:
            queryset = queryset.filter(company_id=company_id)
            if not queryset:
                ParticipantDetail.objects.create(user=self.request.user, company_id=company_id)
                queryset = ParticipantDetail.objects.filter(user=self.request.user, company_id=company_id)

        return queryset

    def create(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = ParticipantDetail.objects.filter(user=self.request.user).first()
        if not instance:
            instance = ParticipantDetail.objects.create(user=self.request.user)
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)


from django.utils import timezone
from django.db.models import Max


class EventHisroryAPIView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        msisdn = request.user.username
        today = timezone.now().date()

        data = QuizPlaySummery.objects.filter(msisdn=msisdn, date=today).values('event_id').annotate(
            Max('round_number'))

        return Response(data)


class PlayHisroryAPIView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        msisdn = request.user.username
        portal = self.request.query_params.get('portal', None)

        leaderboard_data = get_profile_leaderboard(msisdn, portal)

        winner_data = get_profile_winner(msisdn)

        response_data = {
            'leaderboard': leaderboard_data,
            'winner': winner_data
        }

        return Response(response_data)


from apps.quizapp.models import QuizPlaySummery, DailyWinnerHistoryTemp, WeeklyWinnerHistoryTemp

class SudokuTierStatusAPIView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        msisdn = request.user.username
        
        # Sudoku Event Map
        # 152: Starter (Easy)
        # 153: Advanced (Medium)
        # 154: Champion (Hard)
        # 155: Pro (Expert)
        
        # Count Completions
        easy_completions = QuizPlaySummery.objects.filter(
            msisdn=msisdn, event_id=152, right_count__gte=1
        ).count()
        
        medium_completions = QuizPlaySummery.objects.filter(
            msisdn=msisdn, event_id=153, right_count__gte=1
        ).count()
        
        # Count Top Ranks (Daily & Weekly)
        # Easy Top 30
        easy_top_30_daily = DailyWinnerHistoryTemp.objects.filter(
            msisdn=msisdn, event_id=152, serial_no__gt=0, serial_no__lte=30
        ).count()
        easy_top_30_weekly = WeeklyWinnerHistoryTemp.objects.filter(
            msisdn=msisdn, event_id=152, serial_no__gt=0, serial_no__lte=30
        ).count()
        easy_total_top_30 = easy_top_30_daily + easy_top_30_weekly

        # Medium Top 30
        medium_top_30_daily = DailyWinnerHistoryTemp.objects.filter(
            msisdn=msisdn, event_id=153, serial_no__gt=0, serial_no__lte=30
        ).count()
        medium_top_30_weekly = WeeklyWinnerHistoryTemp.objects.filter(
            msisdn=msisdn, event_id=153, serial_no__gt=0, serial_no__lte=30
        ).count()
        medium_total_top_30 = medium_top_30_daily + medium_top_30_weekly
        
        # Hard Top 20 (used to unlock Pro)
        hard_top_20_daily = DailyWinnerHistoryTemp.objects.filter(
            msisdn=msisdn, event_id=154, serial_no__gt=0, serial_no__lte=20
        ).count()
        hard_top_20_weekly = WeeklyWinnerHistoryTemp.objects.filter(
            msisdn=msisdn, event_id=154, serial_no__gt=0, serial_no__lte=20
        ).count()
        hard_total_top_20 = hard_top_20_daily + hard_top_20_weekly
        
        # Active Days in a week count (For Champion [Hard] Event 154)
        active_dates_hard = list(QuizPlaySummery.objects.filter(
            msisdn=msisdn, event_id=154
        ).values_list('date', flat=True).distinct())

        hard_max_active_days_in_week = self.calculate_max_active_days_in_week(active_dates_hard)

        # Logic Execution from Starter to Pro
        
        # Base Tier - Starter (Easy)
        tier_level = 1
        tier_name = 'starter(easy)'
        badge = 'Rising Star'
        price = 20
        
        # Condition 1: Check if Advanced (Medium) is unlocked
        if easy_completions >= 6 or easy_total_top_30 >= 2:
            tier_level = 2
            tier_name = 'advanced(medium)'
            badge = 'Skilled Challenger'
            price = 25
            
            # Condition 2: Check if Champion (Hard) is unlocked
            if medium_completions >= 5 or medium_total_top_30 >= 2:
                tier_level = 3
                tier_name = 'champion(hard)'
                badge = 'Elite Champion'
                price = 30
                
                # Condition 3: Check if Pro (Expert) is unlocked
                if hard_max_active_days_in_week >= 4 or hard_total_top_20 >= 1:
                    tier_level = 4
                    tier_name = 'pro(expert)'
                    badge = 'Sudoku Legend'
                    price = 35

        response_data = {
            'msisdn': msisdn,
            'current_tier': tier_level,
            'tier_name': tier_name,
            'badge': badge,
            'subscription_price': price,
            'stats': {
                'easy_completions': easy_completions,
                'easy_total_top_30': easy_total_top_30,
                'medium_completions': medium_completions,
                'medium_total_top_30': medium_total_top_30,
                'hard_total_top_20': hard_total_top_20,
                'hard_max_active_days_in_week': hard_max_active_days_in_week
            }
        }
        
        return Response(response_data)

    def calculate_max_active_days_in_week(self, date_list):
        from datetime import timedelta
        # Ensure we filter out Nones if any, and sort
        date_list = sorted([d for d in date_list if d])
        if not date_list:
            return 0
        
        max_days = 1
        for i in range(len(date_list)):
            current_date = date_list[i]
            week_end = current_date + timedelta(days=6)
            
            # Count distinct dates within 7 days from `current_date`
            days_in_window = sum(1 for d in date_list if current_date <= d <= week_end)
            if days_in_window > max_days:
                max_days = days_in_window
                
        return max_days
