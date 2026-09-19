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
    "address": "Sr. No. 48/13/3, Shrinagar, Opp. Sajangad Transformer, Rahatani Road, Rahatani, Pune - 411017",
    "sheet_url": "https://script.google.com/macros/s/AKfycbzxdyVF-KVsP_MrqqypEG3t_R16NYmIrR-cACFR-VRvqClhyuLubpGdbV6lxOBuSEkL/exec",
    "sheet_id": "AKfycbzxdyVF-KVsP_MrqqypEG3t_R16NYmIrR-cACFR-VRvqClhyuLubpGdbV6lxOBuSEkL"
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
    
    def add_user(self, email, password_hash, business_name="", subtitle="", tagline="", 
                 mantra="", owner="", number="", address="", logo_path="", full_name=""):
        """Add user with full registration profile details"""
        user_record = {
            "email": email,
            "full_name": full_name or owner,
            "business_name": business_name,
            "subtitle": subtitle,
            "tagline": tagline,
            "mantra": mantra,
            "owner": owner or full_name,
            "number": number,
            "address": address,
            "logo_path": logo_path,
            "password_hash": password_hash,
            "created_date": datetime.now().isoformat()
        }
        self.data['users'][email] = user_record
        
        # Also update active header settings to match user's business profile
        settings = self.get_settings()
        if business_name: settings["business_name"] = business_name
        if subtitle: settings["business_subtitle"] = subtitle
        if tagline: settings["tagline1"] = tagline
        if mantra: settings["top_mantra"] = mantra
        if owner: settings["proprietor"] = owner
        if number: settings["contacts"] = number
        if address: settings["address"] = address
        if logo_path: settings["logo_url"] = logo_path
        settings["user_email"] = email
        self.save_settings(settings)

        self.save_data()
        return True

    def update_user_profile(self, email, profile_dict):
        """Update existing user profile in local DB and sync settings"""
        if email in self.data['users']:
            user = self.data['users'][email]
            for key in ["business_name", "subtitle", "tagline", "mantra", "owner", 
                        "number", "address", "logo_path", "full_name"]:
                if key in profile_dict:
                    user[key] = profile_dict[key]
            
            if "password_hash" in profile_dict and profile_dict["password_hash"]:
                user["password_hash"] = profile_dict["password_hash"]
                
            user["updated_date"] = datetime.now().isoformat()
            self.data['users'][email] = user

            # Sync active settings
            settings = self.get_settings()
            if profile_dict.get("business_name"): settings["business_name"] = profile_dict["business_name"]
            if profile_dict.get("subtitle"): settings["business_subtitle"] = profile_dict["subtitle"]
            if profile_dict.get("tagline"): settings["tagline1"] = profile_dict["tagline"]
            if profile_dict.get("mantra"): settings["top_mantra"] = profile_dict["mantra"]
            if profile_dict.get("owner"): settings["proprietor"] = profile_dict["owner"]
            if profile_dict.get("number"): settings["contacts"] = profile_dict["number"]
            if profile_dict.get("address"): settings["address"] = profile_dict["address"]
            if profile_dict.get("logo_path"): settings["logo_url"] = profile_dict["logo_path"]
            settings["user_email"] = email
            self.save_settings(settings)

            self.save_data()
            return True
        return False
    
    def get_user(self, email):
        """Get user by email"""
        if email in self.data['users']:
            user = self.data['users'][email]
            return {
                "email": email,
                "full_name": user.get('full_name', user.get('owner', '')),
                "business_name": user.get('business_name', ''),
                "subtitle": user.get('subtitle', ''),
                "tagline": user.get('tagline', ''),
                "mantra": user.get('mantra', ''),
                "owner": user.get('owner', user.get('full_name', '')),
                "number": user.get('number', ''),
                "address": user.get('address', ''),
                "logo_path": user.get('logo_path', ''),
                "password_hash": user.get('password_hash', ''),
                "created_date": user.get('created_date', '')
            }
        return None

    def get_user_profile(self, email):
        """Get user profile details dict"""
        return self.get_user(email)
    
    def user_exists(self, email):
        """Check if user exists"""
        return email in self.data['users']
    
    def add_bill(self, bill_id, user_email, bill_number, client_name, client_email, 
                 amount, description, due_date, items_json, synced=False,
                 subtractive_label="", subtractive_amount=0.0, subtractive_rows=None):
        """Add bill locally (offline-first)"""
        rows = []
        if subtractive_rows is not None:
            if isinstance(subtractive_rows, str):
                try:
                    rows = json.loads(subtractive_rows)
                except Exception:
                    rows = []
            elif isinstance(subtractive_rows, list):
                rows = subtractive_rows

        if rows:
            sub_amt = sum(float(r.get('amount', 0) or 0) for r in rows)
            labels = [str(r.get('label', '')).strip() for r in rows if r.get('label')]
            sub_lbl = ", ".join(labels) if labels else "Advance Paid"
        else:
            sub_amt = float(subtractive_amount or 0.0)
            sub_lbl = str(subtractive_label or "")
            if sub_amt > 0 and not sub_lbl:
                sub_lbl = "Advance Paid"
            if sub_amt > 0:
                rows = [{"label": sub_lbl, "amount": sub_amt}]

        bill = {
            "Bill ID": str(bill_id),
            "User Email": str(user_email),
            "Bill Number": str(bill_number),
            "Client Name": str(client_name),
            "Client Contact/Email": str(client_email),
            "Client Email": str(client_email),
            "Amount": str(amount),
            "subtractive_rows": rows,
            "subtractive_label": str(sub_lbl),
            "subtractive_amount": float(sub_amt),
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

    def update_bill(self, bill_id, bill_number=None, client_name=None, client_email=None,
                    amount=None, description=None, due_date=None, items_json=None,
                    subtractive_label=None, subtractive_amount=None, subtractive_rows=None):
        """Update existing bill locally by Bill ID or Bill Number"""
        self.data = self.load_data()
        updated = False
        target_id = str(bill_id).strip()
        for b in self.data.get('bills', []):
            if str(b.get('Bill ID')).strip() == target_id or str(b.get('Bill Number')).strip() == target_id:
                if bill_number is not None: b['Bill Number'] = str(bill_number)
                if client_name is not None: b['Client Name'] = str(client_name)
                if client_email is not None:
                    b['Client Contact/Email'] = str(client_email)
                    b['Client Email'] = str(client_email)
                if amount is not None: b['Amount'] = str(amount)
                if description is not None: b['Description'] = str(description)
                if due_date is not None: b['Due Date'] = str(due_date)
                if items_json is not None: b['Items JSON'] = str(items_json)
                if subtractive_rows is not None:
                    rows = []
                    if isinstance(subtractive_rows, str):
                        try:
                            rows = json.loads(subtractive_rows)
                        except Exception:
                            rows = []
                    elif isinstance(subtractive_rows, list):
                        rows = subtractive_rows
                    b['subtractive_rows'] = rows
                    b['subtractive_amount'] = sum(float(r.get('amount', 0) or 0) for r in rows)
                    labels = [str(r.get('label', '')).strip() for r in rows if r.get('label')]
                    b['subtractive_label'] = ", ".join(labels) if labels else ("Advance Paid" if b['subtractive_amount'] > 0 else "")
                else:
                    if subtractive_label is not None: b['subtractive_label'] = str(subtractive_label)
                    if subtractive_amount is not None: b['subtractive_amount'] = float(subtractive_amount)
                    if subtractive_amount is not None or subtractive_label is not None:
                        amt = float(b.get('subtractive_amount', 0) or 0)
                        lbl = b.get('subtractive_label', 'Advance Paid') or 'Advance Paid'
                        b['subtractive_rows'] = [{"label": lbl, "amount": amt}] if amt > 0 else []
                b['synced'] = False
                b['updated_date'] = datetime.now().isoformat()
                updated = True
                break
        if updated:
            self.save_data()
        return updated

    def get_saved_customers(self, user_email=None):
        """Extract unique customer names and phone numbers from saved bills"""
        bills = self.get_user_bills(user_email)
        cust_map = {}
        for b in bills:
            name = str(b.get('Client Name', '')).strip()
            phone = str(b.get('Client Contact/Email', '') or b.get('Client Email', '')).strip()
            if name:
                key = name.lower()
                if key not in cust_map or (not cust_map[key]['phone'] and phone):
                    cust_map[key] = {'name': name, 'phone': phone}
        return sorted(list(cust_map.values()), key=lambda x: x['name'].lower())
    
    def set_active_user(self, email):
        """Save active logged-in user email for automatic persistent session"""
        self.data['active_user'] = email
        settings = self.get_settings()
        settings['user_email'] = email
        self.save_settings(settings)
        self.save_data()
        return True

    def get_active_user(self):
        """Get active user email if session exists"""
        return self.data.get('active_user')

    def clear_active_user(self):
        """Clear active user session on logout"""
        if 'active_user' in self.data:
            del self.data['active_user']
            self.save_data()
        return True

    def get_user_bills(self, user_email=None):
        """Get all bills for a specific user email sorted reverse chronologically"""
        self.data = self.load_data()
        bills = self.data.get('bills', [])
        
        target_email = user_email or self.get_active_user() or self.get_settings().get('user_email')
        
        if not target_email:
            return []

        for b in bills:
            if "Client Contact/Email" in b and "Client Email" not in b:
                b["Client Email"] = b["Client Contact/Email"]
            if "Client Email" in b and "Client Contact/Email" not in b:
                b["Client Contact/Email"] = b["Client Email"]
            if "synced" not in b:
                b["synced"] = False

        filtered = [b for b in bills if b.get('User Email') == target_email]
        return sorted(filtered, key=lambda x: x.get('Created Date', ''), reverse=True)
    
    def get_unsynced_bills(self, user_email=None):
        """Get bills that have not yet been synced to Google Sheets"""
        bills = self.get_user_bills(user_email=user_email)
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
