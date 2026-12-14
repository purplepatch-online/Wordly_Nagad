from datetime import datetime, timedelta, time

from django.shortcuts import render


# Create your views here.


def get_date(days):
    try:
        days = int(days)
    except:
        days = 0
    return (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')


def result_all_to_object(cursor):
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_previous_day(date=None):
    if not date:
        return (datetime.datetime.now() - timedelta(days=1)).date()
    else:
        try:
            return (datetime.strptime(date, '%Y-%m-%d') - timedelta(days=1)).date()
        except:
            return (datetime.combine(date, time(0, 0, 0)) - timedelta(days=1)).date()



