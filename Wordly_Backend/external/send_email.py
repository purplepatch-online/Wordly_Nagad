import requests
from msal import ConfidentialClientApplication
from quiz_project.settings import CLIENT_ID, CLIENT_SECRET, TENANT_ID, FROM_EMAIL

def get_access_token():
    app = ConfidentialClientApplication(
        client_id=CLIENT_ID,
        client_credential=CLIENT_SECRET,
        authority=f"https://login.microsoftonline.com/{TENANT_ID}"
    )

    scopes = ["https://graph.microsoft.com/.default"]
    result = app.acquire_token_for_client(scopes=scopes)

    if "access_token" in result:
        return result["access_token"]
    else:
        raise Exception(f"Could not acquire token: {result.get('error_description')}")


def send_email(to_emails, subject, html_body):
    token = get_access_token()

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Prepare multiple recipients
    recipients = [{"emailAddress": {"address": email}} for email in to_emails]

    payload = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": "HTML",
                "content": html_body
            },
            "toRecipients": recipients,
            "from": {"emailAddress": {"address": FROM_EMAIL}}
        }
    }

    url = f"https://graph.microsoft.com/v1.0/users/{FROM_EMAIL}/sendMail"
    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 202:
        # print(f"✅ Email sent successfully to {len(to_emails)} recipients!")
        return True
    else:
        # print("❌ Failed:", response.status_code, response.text)
        return False