# scripts/google_sheets.py
import gspread
from google.oauth2.service_account import Credentials
import os

def get_google_sheets_client():
    """Get authenticated Google Sheets client"""
    SERVICE_ACCOUNT_FILE = os.getenv('SERVICE_ACCOUNT_FILE', 'creds/service_account.json')
    scope = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=scope)
    return gspread.authorize(creds)

def open_sheet(client, sheet_id):
    """Open a Google Sheet by ID"""
    return client.open_by_key(sheet_id)