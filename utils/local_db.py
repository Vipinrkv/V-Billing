# utils/local_db.py
import json
import os
from datetime import datetime

LOCAL_DATA_FILE = "v_billings_data.json"
OLD_DEMO_DATA_FILE = ".demo_data.json"

DEFAULT_SETTINGS = {
    "business_name": "Vishwakarma Enterprises",
    "business_subtitle": "Specialist in : Wooden Furnitures",
    "logo_url": "",
    "top_mantra": "|| Shree Ganeshay Namaha ||",
    "proprietor": "Ramkishor\nVishwakarma",
    "contacts": "9096656918\n9075930480",
    "tagline1": "Specialist in : Wooden Furnitures",
    "tagline2": "All Types of Beds & TV ShowCase & Wardrobe & Wooden Doors & Office Table & ETC.",
    "address": "Sr. No. 48/13/3, Shrinagar, Opp. Sajangad Transformer, Rahatani Road, Rahatani, Pune - 411017"
}

class LocalDB:
    """Local offline-first file database for V-Billings"""
    
    def __init__(self, data_file=LOCAL_DATA_FILE):
        self.data_file = data_file
        self.data = self.load_data()
    
    def load_data(self):
        """Load data from JSON file with fallback migration from old demo file"""
        target_file = self.data_file
        if not os.path.exists(target_file) and os.path.exists(OLD_DEMO_DATA_FILE):
            target_file = OLD_DEMO_DATA_FILE

        if os.path.exists(target_file):
            try:
                with open(target_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if "users" not in data:
                        data["users"] = {}
                    if "bills" not in data:
                        data["bills"] = []
                    if "settings" not in data:
                        data["settings"] = DEFAULT_SETTINGS.copy()
                    return data
            except Exception as e:
                print(f"Error loading local data file ({target_file}): {e}")
        
        return {
            "users": {},
            "bills": [],
            "settings": DEFAULT_SETTINGS.copy()
        }
    
    def save_data(self):
        """Save data persistently to local file"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving local data file ({self.data_file}): {e}")
            return False
    
    def add_user(self, email, full_name, business_name, password_hash):
        """Add user"""
        self.data['users'][email] = {
            "email": email,
            "full_name": full_name,
            "business_name": business_name,
            "password_hash": password_hash,
            "created_date": datetime.now().isoformat()
        }
        self.save_data()
        return True
    
    def get_user(self, email):
        """Get user"""
        if email in self.data['users']:
            user = self.data['users'][email]
            return {
                "email": email,
                "full_name": user.get('full_name', ''),
                "business_name": user.get('business_name', ''),
                "password_hash": user.get('password_hash', ''),
                "created_date": user.get('created_date', '')
            }
        return None
    
    def user_exists(self, email):
        """Check if user exists"""
        return email in self.data['users']
    
    def add_bill(self, bill_id, user_email, bill_number, client_name, client_email, 
                 amount, description, due_date, items_json, synced=False):
        """Add bill locally (offline-first)"""
        bill = {
            "Bill ID": str(bill_id),
            "User Email": str(user_email),
            "Bill Number": str(bill_number),
            "Client Name": str(client_name),
            "Client Contact/Email": str(client_email),
            "Client Email": str(client_email),
            "Amount": str(amount),
            "Description": str(description),
            "Created Date": datetime.now().isoformat(),
            "Due Date": str(due_date),
            "Status": "Active",
            "Items JSON": str(items_json),
            "synced": bool(synced),
            "synced_at": datetime.now().isoformat() if synced else None
        }
        self.data['bills'].append(bill)
        self.save_data()
        return True
    
    def get_user_bills(self, user_email=None):
        """Get all bills sorted reverse chronologically"""
        self.data = self.load_data()
        bills = self.data.get('bills', [])
        for b in bills:
            if "Client Contact/Email" in b and "Client Email" not in b:
                b["Client Email"] = b["Client Contact/Email"]
            if "Client Email" in b and "Client Contact/Email" not in b:
                b["Client Contact/Email"] = b["Client Email"]
            if "synced" not in b:
                b["synced"] = False

        if user_email:
            filtered = [b for b in bills if b.get('User Email') == user_email]
            return sorted(filtered, key=lambda x: x.get('Created Date', ''), reverse=True)
            
        return sorted(bills, key=lambda x: x.get('Created Date', ''), reverse=True)
    
    def get_unsynced_bills(self):
        """Get bills that have not yet been synced to Google Sheets"""
        bills = self.get_user_bills()
        return [b for b in bills if not b.get("synced", False)]
    
    def mark_as_synced(self, bill_ids):
        """Mark given bill IDs as synced"""
        if isinstance(bill_ids, str):
            bill_ids = [bill_ids]
            
        updated = False
        for b in self.data.get('bills', []):
            if b.get('Bill ID') in bill_ids or b.get('Bill Number') in bill_ids:
                b['synced'] = True
                b['synced_at'] = datetime.now().isoformat()
                updated = True
                
        if updated:
            self.save_data()
        return updated
    
    def get_settings(self):
        """Get official header settings"""
        return self.data.get("settings", DEFAULT_SETTINGS.copy())
    
    def save_settings(self, settings_dict):
        """Save official header settings"""
        self.data["settings"] = settings_dict
        return self.save_data()

    def authenticate(self):
        """Always returns True for local DB"""
        return True
    
    def create_or_get_spreadsheet(self, name="V-Billings-DB"):
        """No-op for local DB"""
        return None
    
    def update_user_last_login(self, email):
        """Update last login"""
        if email in self.data['users']:
            self.data['users'][email]['last_login'] = datetime.now().isoformat()
            self.save_data()
            return True
        return False

    def recreate_tables(self):
        """Reset or verify structure of local tables"""
        if "bills" not in self.data:
            self.data["bills"] = []
        if "users" not in self.data:
            self.data["users"] = {}
        if "settings" not in self.data:
            self.data["settings"] = DEFAULT_SETTINGS.copy()
        self.save_data()
        return True
