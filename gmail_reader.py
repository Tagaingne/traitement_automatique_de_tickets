# gmail_reader.py

from __future__ import print_function
import os.path
import base64
import time

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/spreadsheets'
]


def get_gmail_service():
    creds = None

    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                print("❌ ERREUR : credentials.json introuvable !")
                return None
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)

        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('gmail', 'v1', credentials=creds)


def get_email_body(payload):
    """
    Extrait le corps texte d'un email (gère les cas simples et multipart).
    """
    body = ""

    # Cas simple : corps directement dans payload
    if 'data' in payload.get('body', {}):
        data = payload['body']['data']
        body = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
        return body

    # Cas multipart : on cherche la partie text/plain
    parts = payload.get('parts', [])
    for part in parts:
        if part.get('mimeType') == 'text/plain':
            data = part.get('body', {}).get('data', '')
            if data:
                body = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
                return body

    return body


def read_all_emails(max_emails: int = 549):
    """
    Lit tous les emails de la boîte (jusqu'à max_emails).
    Retourne une liste de dicts : [{subject, body}, ...]
    """
    service = get_gmail_service()
    if service is None:
        return []

    emails = []
    next_page_token = None
    total_fetched = 0

    print(f"📥 Récupération des emails (max {max_emails})...")

    while total_fetched < max_emails:
        # Nombre à récupérer dans cette page (max 100 par appel)
        batch_size = min(100, max_emails - total_fetched)

        try:
            params = {
                'userId': 'me',
                'maxResults': batch_size
            }
            if next_page_token:
                params['pageToken'] = next_page_token

            results = service.users().messages().list(**params).execute()
            messages = results.get('messages', [])

            if not messages:
                break

            for msg_ref in messages:
                try:
                    time.sleep(0.1)  # pause légère pour éviter le rate limit
                    msg = service.users().messages().get(
                        userId='me',
                        id=msg_ref['id'],
                        format='full'
                    ).execute()

                    payload = msg['payload']
                    headers = payload.get('headers', [])

                    subject = next(
                        (h['value'] for h in headers if h['name'] == "Subject"), ""
                    )
                    body = get_email_body(payload)

                    emails.append({
                        "subject": subject,
                        "body": body
                    })

                    total_fetched += 1
                    print(f"✅ Email {total_fetched}/{max_emails} : {subject[:50]}")

                except HttpError as e:
                    print(f"⚠️ Erreur sur un email : {e}")
                    continue

            # Page suivante ?
            next_page_token = results.get('nextPageToken')
            if not next_page_token:
                break

        except HttpError as e:
            if e.resp.status == 429:
                print("⚠️ Rate limit Gmail, pause 10s...")
                time.sleep(10)
            else:
                raise e

    print(f"\n✅ Total emails récupérés : {len(emails)}")
    return emails


if __name__ == "__main__":
    emails = read_all_emails(max_emails=5)  # test avec 5 d'abord
    for i, email in enumerate(emails):
        print(f"\n--- Email {i+1} ---")
        print("SUJET :", email['subject'])
        print("CORPS :", email['body'][:200])