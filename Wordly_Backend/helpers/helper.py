from datetime import datetime
import json
from django.contrib.auth.models import User
from django.db import connection
from django.http import JsonResponse

from api.constants import  PORTAL_CONFIG_MAPPING, ROBI_PORTALS
from apps.cms.models import Questions, Rules
from apps.quizapp.models import Participant, ParticipantDetail
from helpers.views import get_date


def new_year_tournament_played(msisdn):
    try:
        with connection.cursor() as cursor:
            cursor.callproc('EventPlayedDayCountbyMsisdn',[150,msisdn])
            results = cursor.fetchall()
            data = []
            columns = [col[0] for col in cursor.description]
            for row in results:
                data.append(dict(zip(columns, row)))

            return data[0].get('totalPlayed')
    except:
        return 0
def ondemand_tournament_played(msisdn):
    try:
        with connection.cursor() as cursor:
            cursor.callproc('OndemandEventPlayedDayCountbyMsisdn',[150,msisdn])
            results = cursor.fetchall()
            data = []
            columns = [col[0] for col in cursor.description]
            for row in results:
                data.append(dict(zip(columns, row)))

            return data[0].get('totalPlayed')
    except:
        return 0

def get_leaderboard(msisdn):
    try:
        with connection.cursor() as cursor:
            cursor.callproc('sp_quiz_leaderboard_new')
            results = cursor.fetchall()
            # print(results)
            data = []
            columns = [col[0] for col in cursor.description]
            for row in results:
                data.append(dict(zip(columns, row)))
            # print(data)
            filtered_data = list(filter(lambda x: (str(x.get('msisdn')) == str(msisdn)), data))
            # print(filtered_data)
            try:
                return filtered_data[0]
            except:
                return {
                    "User_Rank": 0,
                    "msisdn": msisdn,
                    "score": 0,
                    "time_taken": 0,
                    "round_number": 0,
                    "win": 0
                }
            return {
                "User_Rank": 0,
                "msisdn": msisdn,
                "score": 0,
                "time_taken": 0,
                "round_number": 0,
                "win": 0
            }
    except:
        return {
            "User_Rank": 0,
            "msisdn": msisdn,
            "score": 0,
            "time_taken": 0,
            "round_number": 0,
            "win": 0
        }


def get_profile_winner(msisdn):
    start_date = '2025-01-02'
    end_date = '2025-01-08'


    data = []


    with connection.cursor() as cursor:
        cursor.callproc('QuizardWinnerSP', [start_date, end_date, msisdn])

        results = cursor.fetchall()

        columns = [col[0] for col in cursor.description]


        for row in results:
            data.append(dict(zip(columns, row)))
    print(data)

    return data

# def get_profile_winner(msisdn):
#     with connection.cursor() as cursor:
#         cursor.callproc('WinnerListProfileOnTournament', [msisdn])
#         data = []
#         columns = [col[0] for col in cursor.description]
#         results = cursor.fetchall()
#         for row in results:
#             data.append(dict(zip(columns, row)))
#         if not len(data):
#             data = [
#                 {
#                     "User_Rank": 0,
#                     "msisdn": msisdn,
#                     "score": 0,
#                     "time_taken": 0
#                 }
#             ]
#
#         return data
#     return [
#         {
#             "User_Rank": 0,
#             "msisdn": msisdn,
#             "score": 0,
#             "time_taken": 0
#         }
#     ]

# def get_profile_winner(msisdn, portal):
#     with connection.cursor() as cursor:
#         # Determine the stored procedure based on the portal
#         if portal == 15:
#             procedure_name = 'WinnerListProfileOnTournament'
#         elif portal == 18:
#             procedure_name = 'WinnerListProfileWordly'
#         else:
#             return [
#                 {
#                     "User_Rank": 0,
#                     "msisdn": msisdn,
#                     "score": 0,
#                     "time_taken": 0
#                 }
#             ]
#
#         # Call the chosen stored procedure
#         cursor.callproc(procedure_name, [msisdn])
#
#         # Fetch the results
#         data = []
#         columns = [col[0] for col in cursor.description]
#         results = cursor.fetchall()
#         for row in results:
#             data.append(dict(zip(columns, row)))
#
#         # If no data is returned, use default values
#         if not data:
#             data = [
#                 {
#                     "User_Rank": 0,
#                     "msisdn": msisdn,
#                     "score": 0,
#                     "time_taken": 0
#                 }
#             ]
#
#         return data



def get_profile_winner_wordly(msisdn):
    with connection.cursor() as cursor:
        cursor.callproc('WinnerListProfileWordly', [msisdn])
        data = []
        columns = [col[0] for col in cursor.description]
        results = cursor.fetchall()
        for row in results:
            data.append(dict(zip(columns, row)))
        if not len(data):
            data = [
                {
                    "User_Rank": 0,
                    "msisdn": msisdn,
                    "score": 0,
                    "time_taken": 0
                }
            ]

        return data
    return [
        {
            "User_Rank": 0,
            "msisdn": msisdn,
            "score": 0,
            "time_taken": 0
        }
    ]


def get_new_year_score(msisdn):
        start_date = '2025-07-01'
        end_date = datetime.now().strftime('%Y-%m-%d')
        try:
            with connection.cursor() as cursor:
                cursor.callproc('tournamentTotalWinnerListAll',[start_date,end_date,150])
                results = cursor.fetchall()
                data = []
                columns = [col[0] for col in cursor.description]
                for row in results:
                    data.append(dict(zip(columns, row)))
                print('New Year Data :',data)
                filtered_data = list(filter(lambda x: (str(x.get('msisdn')) == str(msisdn)), data))

                try:
                    item_response = filtered_data[0]
                    item_response['event_id'] = 150

                    return item_response
                except:
                    item_response = {
                        "User_Rank": 0,
                        "msisdn": msisdn,
                        "score": 0,
                        "time_taken": 0,
                        "round_number": 0,
                        "win": 0,
                        "event_id": 150
                    }
                    return item_response

            # return JsonResponse(data, safe=False)

        except Exception as e:
            item_response = {
                "User_Rank": 0,
                "msisdn": msisdn,
                "score": 0,
                "time_taken": 0,
                "round_number": 0,
                "win": 0,
                "event_id": 150
            }

            return item_response

def get_profile_leaderboard(msisdn,portal=15,event_id=None):
    try:
        portal = int(portal)
    except (TypeError, ValueError):
        portal = 0
    parent_company_id = PORTAL_CONFIG_MAPPING.get(portal, portal)
    rules = Rules.objects.filter(status='active', company_id=parent_company_id)
    if event_id is not None:
        rules = rules.filter(id=event_id)
    response_data = []
    # msisdn = 1837741405
    # msisdn= 1738717972
    for item in rules:
        item_response = {
            "User_Rank": 0,
            "msisdn": msisdn,
            "score": 0,
            "time_taken": 0,
            "round_number": 0,
            "win": 0,
            "event_id": item.id
        }
        # print(item.id)
        try:
            from helpers.database_routines import fetch_routine_rows
            if portal in ROBI_PORTALS:
                data = fetch_routine_rows(connection, 'sp_quiz_leaderboard_new_portal', [item.id, portal])
            else:
                data = fetch_routine_rows(connection, 'sp_quiz_leaderboard_new', [item.id])
            filtered_data = list(filter(lambda x: (str(x.get('msisdn')) == str(msisdn)), data))
            # print(filtered_data)
            try:
                item_response = filtered_data[0]
                item_response['event_id'] = item.id
            except:
                item_response = {
                    "User_Rank": 0,
                    "msisdn": msisdn,
                    "score": 0,
                    "time_taken": 0,
                    "round_number": 0,
                    "win": 0,
                    "event_id": item.id
                }

        except:
            if event_id is not None:
                raise
            item_response = {
            "User_Rank": 0,
            "msisdn": msisdn,
            "score": 0,
            "time_taken": 0,
            "round_number": 0,
            "win": 0,
            "event_id": item.id
            }

        response_data.append(item_response)

    return response_data


def get_winner_data(event_id, days, company_id):
    with connection.cursor() as cursor:
        print(f'Call Winner SP for event {event_id} and days {days} and portal {company_id}----- ===== -----')
        # cursor.callproc('sp_quiz_winners', [event_id,days])
        # cursor.callproc('sp_quiz_winners_new', [event_id, days])
        cursor.callproc('player_test', [event_id, days, company_id])
        results = cursor.fetchall()
        # print(results)
        data = []
        columns = [col[0] for col in cursor.description]
        for row in results:
            # print(row)
            row_data = dict(zip(columns, row))
            if row_data['win'] == 1:
                row_data['user'] = User.objects.filter(username=row_data['msisdn']).first().id
                row_data['winner'] = row_data['win']
                row_data['date'] = get_date(days)
                row_data['event'] = event_id
                print(row_data)
                data.append(row_data)
        return data


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip



def write_log(data):
    file_name = datetime.datetime.now().timestamp()
    directory_name = datetime.datetime.now().strftime('%Y-%m-%d-%H')
    with open(f'{file_name}.json', 'w') as f:
        json.dump(data, f)