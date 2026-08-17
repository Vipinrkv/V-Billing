# utils/database.py
import gspread
import pandas as pd
from google.oauth2.service_account import Credentials
from google.auth.transport.requests import Request
import json
import os
import certifi
from datetime import datetime

# Auto-fix invalid system CA bundle path on Windows
for ca_var in ['CURL_CA_BUNDLE', 'REQUESTS_CA_BUNDLE', 'SSL_CERT_FILE']:
    val = os.environ.get(ca_var)
    if val and not os.path.exists(val):
        os.environ.pop(ca_var, None)

import requests

# Google Sheets scope
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]

class GoogleSheetsDB:
    """Handle Google Sheets operations"""
    
    def __init__(self, credentials_file='credentials.json'):
        self.credentials_file = credentials_file
        self.client = None
        self.spreadsheet = None
        self._authenticated = False
        self._spreadsheet_name = None
    
    def _get_client(self):
        """Client creation with token verification"""
        try:
            req = Request()
            # Check environment variable
            env_creds = os.getenv("GOOGLE_CREDENTIALS_JSON")
            if env_creds:
                try:
                    creds_info = json.loads(env_creds)
                    creds = Credentials.from_service_account_info(
                        creds_info,
                        scopes=SCOPES
                    )
                    creds.refresh(req)
                    return gspread.authorize(creds)
                except Exception as env_err:
                    print(f"Failed to authenticate with GOOGLE_CREDENTIALS_JSON: {env_err}")
            
            # Fallback to credentials.json file
            if os.path.exists(self.credentials_file):
                creds = Credentials.from_service_account_file(
                    self.credentials_file, 
                    scopes=SCOPES
                )
                creds.refresh(req)
                return gspread.authorize(creds)
            return None
        except Exception as e:
            print(f"Authentication failed: {e}")
            return None
    
    def authenticate(self):
        """Authenticate with Google Sheets"""
        if not self._authenticated or self.client is None:
            self.client = self._get_client()
            self._authenticated = self.client is not None
        return self._authenticated
    
    def _get_spreadsheet(self, spreadsheet_name):
        """Spreadsheet creation or opening"""
        try:
            return self.client.open(spreadsheet_name)
        except gspread.exceptions.SpreadsheetNotFound:
            return self.client.create(spreadsheet_name)
        except Exception as e:
            print(f"Error opening spreadsheet {spreadsheet_name}: {e}")
            return None
    
    def create_or_get_spreadsheet(self, spreadsheet_name="V-Billings-DB"):
        """Create or get existing spreadsheet"""
        if self.client is None:
            if not self.authenticate():
                return None
        if self.spreadsheet is None or self._spreadsheet_name != spreadsheet_name:
            self.spreadsheet = self._get_spreadsheet(spreadsheet_name)
            self._spreadsheet_name = spreadsheet_name
        return self.spreadsheet
    
    def create_worksheet(self, sheet_name, headers=None):
        """Create a new worksheet and initialize headers if it's new"""
        if self.spreadsheet is None:
            self.create_or_get_spreadsheet("V-Billings-DB")
        if self.spreadsheet is None:
            return None
        try:
            worksheet = self.spreadsheet.worksheet(sheet_name)
        except gspread.exceptions.WorksheetNotFound:
            worksheet = self.spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=20)
            if headers:
                try:
                    worksheet.insert_row(headers, 1)
                except Exception as e:
                    print(f"Failed to insert headers: {e}")
        except Exception as e:
            print(f"Worksheet creation error: {e}")
            return None
        return worksheet
    
    def setup_users_sheet(self):
        """Setup users worksheet with headers"""
        headers = ["Email", "Full Name", "Business Name", "Password Hash", "Created Date", "Last Login"]
        return self.create_worksheet("Users", headers=headers)
    
    def setup_bills_sheet(self):
        """Setup bills worksheet with headers matching target schema"""
        headers = ["Bill ID", "User Email", "Business Name", "Bill Number", "Client Name", "Client Email", 
                   "Amount", "Description", "Created Date", "Due Date", "Status", "Items JSON"]
        return self.create_worksheet("Bills", headers=headers)
    
    def add_user(self, email, full_name, business_name, password_hash):
        """Add new user to database"""
        try:
            worksheet = self.setup_users_sheet()
            if not worksheet:
                return False
            data = [email, full_name, business_name, password_hash, datetime.now().isoformat(), ""]
            worksheet.append_row(data)
            return True
        except Exception as e:
            print(f"Error adding user: {e}")
            return False
    
    def get_user(self, email):
        """Get user by email"""
        try:
            worksheet = self.setup_users_sheet()
            if not worksheet:
                return None
            cell = worksheet.find(email)
            if cell:
                row = worksheet.row_values(cell.row)
                while len(row) < 6:
                    row.append("")
                return {
                    "email": row[0],
                    "full_name": row[1],
                    "business_name": row[2],
                    "password_hash": row[3],
                    "created_date": row[4]
                }
            return None
        except Exception as e:
            print(f"Error getting user: {e}")
            return None
    
    def user_exists(self, email):
        """Check if user exists"""
        try:
            worksheet = self.setup_users_sheet()
            if not worksheet:
                return False
            cell = worksheet.find(email)
            return cell is not None
        except gspread.exceptions.CellNotFound:
            return False
        except Exception as e:
            print(f"Error checking user: {e}")
            return False
    
    def add_bill(self, bill_id, user_email, bill_number, client_name, client_email, 
                 amount, description, due_date, items_json, business_name="Vishwakarma Enterprises"):
        """Add new bill to Google Sheets database"""
        try:
            worksheet = self.setup_bills_sheet()
            if not worksheet:
                return False
            
            data = [
                str(bill_id),
                str(user_email),
                str(business_name),
                str(bill_number),
                str(client_name),
                str(client_email),
                str(amount),
                str(description),
                datetime.now().isoformat(),
                str(due_date),
                "Active",
                str(items_json)
            ]
            
            worksheet.append_row(data)
            return True
        except Exception as e:
            print(f"Error adding bill: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_user_bills(self, user_email=None):
        """Get all bills from database"""
        try:
            worksheet = self.setup_bills_sheet()
            if not worksheet:
                return []
            
            all_values = worksheet.get_all_values()
            if not all_values or len(all_values) <= 1:
                return []
            
            headers = all_values[0]
            data_rows = all_values[1:]
            
            bills = []
            for row in data_rows:
                if not row or not any(row):
                    continue
                
                bill_dict = {}
                for i, header in enumerate(headers):
                    bill_dict[header] = row[i] if i < len(row) else ""
                
                if "Client Contact/Email" in bill_dict and "Client Email" not in bill_dict:
                    bill_dict["Client Email"] = bill_dict["Client Contact/Email"]
                if "Client Email" in bill_dict and "Client Contact/Email" not in bill_dict:
                    bill_dict["Client Contact/Email"] = bill_dict["Client Email"]

                bills.append(bill_dict)
            
            if user_email:
                filtered = [b for b in bills if b.get('User Email') == user_email]
                if filtered:
                    return filtered

            return bills
        except Exception as e:
            print(f"Error getting user bills: {e}")
            return []

    def update_user_last_login(self, email):
        """Update last login timestamp"""
        try:
            worksheet = self.setup_users_sheet()
            if not worksheet:
                return False
            cell = worksheet.find(email)
            if cell:
                worksheet.update_cell(cell.row, 6, datetime.now().isoformat())
                return True
            return False
        except Exception as e:
            print(f"Error updating last login: {e}")
            return False

    def recreate_tables(self):
        """Verify or recreate sheet headers"""
        try:
            self.create_or_get_spreadsheet("V-Billings-DB")
            self.setup_users_sheet()
            self.setup_bills_sheet()
            return True
        except Exception as e:
            print(f"Error recreating tables: {e}")
            return False
