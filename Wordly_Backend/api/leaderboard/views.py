# from rest_framework.authentication import TokenAuthentication
from api.constants import  ROBI_PORTALS
from quiz_project.authentication import ExpiringTokenAuthentication as TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from django.db.models import OuterRef, Subquery, F, Value, Window
from django.db.models.functions import RowNumber
from datetime import date, timedelta
from django.http import JsonResponse
from django.db import connection, DatabaseError
from helpers.database_routines import fetch_routine_rows
from rest_framework.views import APIView


from apps.cms.models import *
from apps.quizapp.models import *
from datetime import datetime, timedelta

from datetime import date
from django.db.models import F, Window
from django.db.models.functions import RowNumber, DenseRank

# def leaderboard_api(request):
#     event_id = request.GET.get('event_id',0)
#     print(f'sp_quiz_leaderboard({event_id})')
#     with connection.cursor() as cursor:
#         cursor.callproc('sp_quiz_leaderboard',[event_id])
#         results = cursor.fetchall()
#         data = []
#         columns = [col[0] for col in cursor.description]  # Extract the column names
#         for row in results:
#             data.append(dict(zip(columns, row)))  # Convert each row to a dictionary
#         return JsonResponse(data, safe=False)
# class LeaderboardAPIView(APIView):
#     def get(self, request):
#         event_id = request.GET.get('event_id', 0)
#         portal = request.GET.get('portal', 0)
#         print(f'sp_quiz_leaderboard_new({event_id})')
#
#         with connection.cursor() as cursor:
#             cursor.callproc('sp_quiz_leaderboard_new', [event_id])
#             results = cursor.fetchall()
#             data = []
#             columns = [col[0] for col in cursor.description]
#             for row in results:
#                 row_dict = dict(zip(columns, row))
#                 if "1798533533" in str(row_dict.values()):
#                     continue
#                 data.append(row_dict)
#
#         return JsonResponse(data, safe=False)


from django.http import JsonResponse
from django.db import connection
from rest_framework.views import APIView


class LeaderboardAPIView(APIView):
    def get(self, request):
        def to_int(value, default=0):
            try:
                return int(value)
            except (TypeError, ValueError):
                return default

        event_id = to_int(request.GET.get('event_id'))
        portal = to_int(request.GET.get('portal'))

        # choose stored procedure based on portal
        if portal in ROBI_PORTALS :
            sp_name = "sp_quiz_leaderboard_new_portal"
            params = [event_id, portal]
        else:
            sp_name = "sp_quiz_leaderboard_new"
            params = [event_id]

        print(f"Calling {sp_name}({params})")

        try:
            rows = fetch_routine_rows(connection, sp_name, params)
        except (DatabaseError, ValueError):
            import logging
            logging.getLogger(__name__).exception('Leaderboard routine failed: %s', sp_name)
            return Response({'detail': 'Leaderboard is temporarily unavailable.'}, status=503)
        data = [row for row in rows if "1798533533" not in str(row.values())]

        return JsonResponse(data, safe=False)

class UserLeaderboardAPI(APIView):
    # authentication_classes = (TokenAuthentication,)
    # permission_classes = (IsAuthenticated,)
    def get(self, requests):
        # print(self.kwargs,msisdn)

        msisdn = self.request.user.username
        try:
            with connection.cursor() as cursor:
                cursor.callproc('sp_quiz_leaderboard_new')
                results = cursor.fetchall()
                data = []
                columns = [col[0] for col in cursor.description]
                for row in results:
                    data.append(dict(zip(columns, row)))
                filtered_data = list(filter(lambda x: (x.get('msisdn') == msisdn), data))
                try:
                    return Response(filtered_data[0])
                except:
                    return Response({
                        "User_Rank": 0,
                        "msisdn": msisdn,
                        "score": 0,
                        "time_taken": 0,
                        "win": 0
                    })
            return Response({
                "User_Rank": 0,
                "msisdn": msisdn,
                "score": 0,
                "time_taken": 0,
                "win": 0
            })
        except:
            return Response({
                "User_Rank": 0,
                "msisdn": msisdn,
                "score": 0,
                "time_taken": 0,
                "win": 0
            })


def get_memorymatch_leaderboard(event_id, difficulty=None, msisdn=None):
    from django.db.models import F, Window
    from django.db.models.functions import RowNumber
    from datetime import date
    today = date.today()
    rule = Rules.objects.filter(id=event_id).first()
    if not rule:
        return []
    
    filters = {
        'event_id': event_id,
        'created_at__date': today
    }
    
    # Only filter by difficulty if a specific difficulty is provided
    if difficulty is not None:  # Changed from 'if difficulty:' to 'if difficulty is not None:'
        filters['difficulty_level'] = difficulty


    if msisdn:
        filters['msisdn'] = msisdn
    
    # Step 1: Get best attempt per user
    ranked_attempts = (
        MemoryMatchParticipant.objects.filter(**filters)
        .annotate(
            ranked_order=Window(
                expression=RowNumber(),
                partition_by=[F('msisdn')],
                order_by=[F('total_time').asc()]
            )
        )
        .filter(ranked_order=1)  # Only best attempt per msisdn
        .order_by('total_time')  # Order by total_time
    )
    
    # Step 2: Convert to list and manually assign ranks
    leaderboard_list = list(ranked_attempts.values(
        'id', 'user_id', 'msisdn', 'total_time', 'round_number',
        'event_id', 'portal_id', 'useragent', 'domain', 'origin',
        'difficulty_level', 'created_at', 'updated_at', 'ranked_order'
    ))
    
    # Assign user_rank manually
    current_rank = 1
    prev_time = None
    for i, participant in enumerate(leaderboard_list):
        if prev_time is not None and participant['total_time'] != prev_time:
            current_rank = i + 1
        participant['user_rank'] = current_rank
        prev_time = participant['total_time']
    
    # Return top 50
    return leaderboard_list[:50]



class MemoryMatchLeaderboard(APIView):
    def get(self, request):
        event_id = request.query_params.get('event_id', 151)
        difficulty = request.query_params.get('difficulty', 'easy')
        leaderboard_data = get_memorymatch_leaderboard(event_id, difficulty)
        # leaderboard_data = get_memorymatch_leaderboard(event_id)
        # leaderboard_data = list(leaderboard_data.values())
        leaderboard_data = list(leaderboard_data)
        return Response(leaderboard_data)


class WinnerAPIView(APIView):
    def get(self, request):
        print(f'WinnerListOnTournament')
        # portal = self.request.query_params('portal')

        with connection.cursor() as cursor:
            cursor.callproc('WinnerListOnTournament')
            results = cursor.fetchall()
            data = []
            # print(results)
            columns = [col[0] for col in cursor.description]  # Extract the column names
            for row in results:
                data.append(dict(zip(columns, row)))  # Convert each row to a dictionary

        return JsonResponse(data, safe=False)


class WinnerWordlyAPIView(APIView):
    def get(self, request):
        print(f'WinnerListWordly')
        # portal = self.request.query_params('portal')

        with connection.cursor() as cursor:
            cursor.callproc('WinnerListWordly')
            results = cursor.fetchall()
            data = []
            # print(results)
            columns = [col[0] for col in cursor.description]  # Extract the column names
            for row in results:
                data.append(dict(zip(columns, row)))  # Convert each row to a dictionary

        return JsonResponse(data, safe=False)


class WordlyWeeklyWinner(APIView):
    # authentication_classes = (TokenAuthentication,)
    # permission_classes = (IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        try:
            with connection.cursor() as cursor:
                cursor.callproc('WeeklyWinnerWordlySP')
                results = cursor.fetchall()


                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class WordlyCurrentWeekWinner(APIView):
    # authentication_classes = (TokenAuthentication,)
    # permission_classes = (IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        try:
            with connection.cursor() as cursor:
                cursor.callproc('CurrentWeekWinnerWordlySP')
                results = cursor.fetchall()


                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


class WordlyDailyWinner(APIView):
    # authentication_classes = (TokenAuthentication,)
    # permission_classes = (IsAuthenticated,)
    def get(self, request, *args, **kwargs):
        try:
            with connection.cursor() as cursor:
                cursor.callproc('DailyWinnerWordlySP')
                results = cursor.fetchall()


                columns = [col[0] for col in cursor.description]

                data = [dict(zip(columns, row)) for row in results]

            return JsonResponse(data, safe=False)

        except Exception as e:
            # Handle exceptions that might occur during the database query
            return Response({"error": str(e)}, status=500)


def get_memorymatch_winners(event_id, mode='daily'):
    """
    Returns top 10 winners per difficulty level based on `mode`:
    - 'daily'  => plays from yesterday
    - 'weekly' => plays from last 7 days (excluding today)
    """
    if mode not in ['daily', 'weekly']:
        raise ValueError("Mode must be 'daily' or 'weekly'")

    # Set date filters
    today = date.today()
    if mode == 'daily':
        from_date = to_date = today - timedelta(days=1)
    else:
        from_date = today - timedelta(days=7)
        to_date = today - timedelta(days=1)

    # Get rule and company info
    rule = Rules.objects.filter(id=event_id).first()
    if not rule:
        return {'easy': [], 'medium': [], 'hard': []}

    company_id = rule.company.pk
    result = {}

    # Iterate over all difficulty levels
    for difficulty in ['easy', 'medium', 'hard']:
        # Subquery for participant profile info
        profile_subquery = ParticipantDetail.objects.filter(
            user=OuterRef('user'),
            company_id=company_id,
            is_verified=True
        )

        # Base filtered queryset
        plays = MemoryMatchParticipant.objects.filter(
            event_id=event_id,
            difficulty_level=difficulty,
            created_at__date__range=(from_date, to_date)
        )

        # Select best attempt per msisdn
        best_plays = plays.annotate(
            best_play=Window(
                expression=RowNumber(),
                partition_by=[F('msisdn')],
                order_by=F('total_time').asc()
            )
        ).filter(best_play=1)

        # Final leaderboard with rank and profile info
        leaderboard = best_plays.annotate(
            rank=Window(
                expression=RowNumber(),
                order_by=F('total_time').asc()
            ),
            name=Subquery(profile_subquery.values('name')[:1]),
            avatar_id=Subquery(profile_subquery.values('avatar_id')[:1]),
            avatar_img=Subquery(profile_subquery.values('avatar_img')[:1])
        ).order_by('total_time')[:10]

        result[difficulty] = leaderboard

    return result


class DailyMemoryMatchWinnerAPIView(APIView):
    def get(self, request):
        event_id = request.query_params.get('event_id', 151)
        winners = get_memorymatch_winners(event_id, mode='daily')
        return Response(winners)


class WeeklyMemoryMatchWinnerAPIView(APIView):
    def get(self, request):
        event_id = request.query_params.get('event_id', 151)
        winners = get_memorymatch_winners(event_id, mode='weekly')
        return Response(winners)
    
class WeeklyMemoryMatchWinnerssAPIView(APIView):
    def get(self, request):
        event_id = request.query_params.get('event_id', 151)
        winners = get_memorymatch_winners(event_id, mode='weekly')
        return Response(winners)

