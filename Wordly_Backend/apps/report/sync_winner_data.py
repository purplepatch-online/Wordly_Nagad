import requests
from datetime import datetime, timedelta
def sync_winner_data(days, company_id):
    base_url = "http://127.0.0.1:8005/report/sync-winner-data/"

    for day in range(days, -1, -1):
        url = f"{base_url}?days={day}&company_id={company_id}"

        response = requests.get(url)
        if response.status_code == 200:
            print(f"Successfully synced data for day {day}")
        else:
            print(f"Failed to sync data for day {day}, Status Code: {response.status_code}")

if __name__ == "__main__":
    days = int(input("Enter the number of days (e.g., 19): "))
    company_id = int(input("Enter the company ID (e.g., 15): "))

    sync_winner_data(days, company_id)


