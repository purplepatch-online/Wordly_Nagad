import requests
from datetime import datetime, timedelta

base_url = "http://127.0.0.1:8005/money/calldailywinnersp/"

start_date = datetime(2024, 12, 12)
end_date = datetime(2025, 1, 7)
portal = 18


current_date = start_date
while current_date <= end_date:
    date_str = current_date.strftime('%Y-%m-%d')


    params = {'start_date': date_str, 'end_date': date_str, 'portal': portal}

    response = requests.get(base_url, params=params)

    if response.status_code == 200:
        print(f"Successfully hit the URL with date={date_str} and portal={portal}")
    else:
        print(f"Failed to hit the URL with date={date_str}. Status code: {response.status_code}")

    # Move to the next day
    current_date += timedelta(days=1)
