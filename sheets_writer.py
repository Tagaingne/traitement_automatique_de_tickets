# sheets_writer.py

from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
import os

SPREADSHEET_ID = "1oSKOp2MazRQffSn0YsJqce4QZpzkbKZN-4jbQYn60tg"

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/spreadsheets'
]

# Correspondance catégorie → nom de l'onglet
SHEET_NAMES = {
    "Problème technique informatique": "Problème technique informatique",
    "Demande administrative": "Demande administrative",
    "Problème d'accès / authentification": "Problème d'accès / authentification",
    "Demande de support utilisateur": "Demande de support utilisateur",
    "Bug ou dysfonctionnement d'un service": "Bug ou dysfonctionnement d'un service",
}


def get_sheets_service():
    """
    Charge les credentials depuis token.json et retourne le service Sheets.
    """
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())

    return build('sheets', 'v4', credentials=creds)


def write_ticket(categorie: str, sujet: str, urgence: str, synthese: str):
    """
    Écrit une ligne dans l'onglet correspondant à la catégorie.
    """
    service = get_sheets_service()

    sheet_name = SHEET_NAMES.get(categorie)
    if not sheet_name:
        print(f"⚠️ Catégorie inconnue : {categorie}")
        return

    range_name = f"'{sheet_name}'!A:C"
    values = [[sujet, urgence, synthese]]
    body = {'values': values}

    service.spreadsheets().values().append(
        spreadsheetId=SPREADSHEET_ID,
        range=range_name,
        valueInputOption='RAW',
        insertDataOption='INSERT_ROWS',
        body=body
    ).execute()

    print(f"✅ Ticket écrit dans '{sheet_name}' : {sujet[:40]}")


if __name__ == "__main__":
    # Test rapide
    write_ticket(
        categorie="Demande administrative",
        sujet="Test sujet",
        urgence="Faible",
        synthese="Ceci est un test d'écriture dans le sheet."
    )