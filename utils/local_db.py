# utils/local_db.py
import json
import os
from datetime import datetime

DEMO_DATA_FILE = ".demo_data.json"

class LocalDB:
    """Local database for demo/testing without Google Sheets"""
    
    def __init__(self):
        self.data = self.load_data()
    
    def load_data(self):
        """Load data from file"""
        if os.path.exists(DEMO_DATA_FILE):
            try:
                with open(DEMO_DATA_FILE, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading demo data: {e}")
        return {"users": {}, "bills": []}
    
    def save_data(self):
        """Save data to file"""
        try:
            with open(DEMO_DATA_FILE, 'w') as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            print(f"Error saving demo data: {e}")
    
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
                "full_name": user['full_name'],
                "business_name": user['business_name'],
                "password_hash": user['password_hash'],
                "created_date": user['created_date']
            }
        return None
    
    def user_exists(self, email):
        """Check if user exists"""
        return email in self.data['users']
    
    def add_bill(self, bill_id, user_email, bill_number, client_name, client_email, 
                 amount, description, due_date, items_json):
        """Add bill"""
        self.data['bills'].append({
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
            "Items JSON": str(items_json)
        })
        self.save_data()
        return True
    
    def get_user_bills(self, user_email=None):
        """Get all bills"""
        bills = self.data.get('bills', [])
        for b in bills:
            if "Client Contact/Email" in b and "Client Email" not in b:
                b["Client Email"] = b["Client Contact/Email"]
            if "Client Email" in b and "Client Contact/Email" not in b:
                b["Client Contact/Email"] = b["Client Email"]

        if user_email:
            filtered = [b for b in bills if b.get('User Email') == user_email]
            return filtered
            
        return bills
    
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
        """Reset or structure local tables"""
        if "bills" not in self.data:
            self.data["bills"] = []
        if "users" not in self.data:
            self.data["users"] = {}
        self.save_data()
        return True
