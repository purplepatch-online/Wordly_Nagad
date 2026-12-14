# import requests
#
# base_url = "https://cms.quizard.live/report/sync_revenue_report/"
# days_range = range(0, 7)  # From day=0 to day=30
#
# for day in days_range:
#     params = {'day': day}
#     response = requests.get(base_url, params=params)
#
#     if response.status_code == 200:
#         print(f"Successfully hit the URL with day={day}")
#     else:
#         print(f"Failed to hit the URL with day={day}. Status code: {response.status_code}")

from django.db import connection
from datetime import datetime, timedelta

import requests

base_url = "http://127.0.0.1:8005/report/sync_revenue_report/"
days_range = range(6, -1, -1)

for day in days_range:
    params = {'day': day}
    response = requests.get(base_url, params=params)

    if response.status_code == 200:
        print(f"Successfully hit the URL with day={day}")
    else:
        print(f"Failed to hit the URL with day={day}. Status code: {response.status_code}")


