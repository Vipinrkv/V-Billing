# utils/db_factory.py
import os
from utils.database import GoogleSheetsDB
from utils.local_db import LocalDB

_local_db_instance = None
_google_db_instance = None

def is_google_configured():
    """Check if Google Sheets API credentials or Apps Script Web App URL are configured"""
    if os.getenv("GOOGLE_CREDENTIALS_JSON"):
        return True
    if os.path.exists('credentials.json'):
        return True
    try:
        local_db = get_db()
        cfg = local_db.get_settings()
        if cfg.get("sheet_url") and cfg.get("sheet_url").strip():
            return True
    except Exception:
        pass
    return False

def get_db():
    """Return the primary local offline-first database client"""
    global _local_db_instance
    if _local_db_instance is None:
        _local_db_instance = LocalDB()
    return _local_db_instance

def get_google_db():
    """Return Google Sheets DB client if configured, otherwise None"""
    global _google_db_instance
    if is_google_configured():
        if _google_db_instance is None:
            _google_db_instance = GoogleSheetsDB()
        return _google_db_instance
    return None

def get_db_mode():
    """Return friendly name of DB status"""
    if is_google_configured():
        return "Offline-First (Cloud Enabled)"
    return "Offline (Local File Storage)"
