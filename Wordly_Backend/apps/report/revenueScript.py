import requests
import time

BASE_URL = "http://127.0.0.1:8005/report/sync_revenue_report/?day={}"

def fetch_report_for_day(day):
    while True:
        response = requests.get(BASE_URL.format(day))
        if response.status_code == 200:
            print(f"Successfully fetched data for day {day}")
            break
        else:
            print(f"Failed to fetch data for day {day}, Status Code: {response.status_code}. Retrying...")
            time.sleep(5)

def fetch_reports():
    for day in range(5, -1, -1):
        fetch_report_for_day(day)

if __name__ == "__main__":
    fetch_reports()
