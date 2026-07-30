# utils/db_factory.py
import os
import json
import streamlit as st
from utils.database import GoogleSheetsDB
from utils.local_db import LocalDB

def is_google_configured():
    """Check if Google Sheets API credentials are configured"""
    if os.getenv("GOOGLE_CREDENTIALS_JSON"):
        return True
    if os.path.exists('credentials.json'):
        return True
    return False

def get_db():
    """Return the active database client (GoogleSheetsDB or LocalDB)"""
    # Initialize connection state in session_state if not present
    if "db_backend" not in st.session_state:
        if is_google_configured():
            try:
                # Attempt to authenticate
                sheets_db = GoogleSheetsDB()
                if sheets_db.authenticate():
                    st.session_state.db_backend = "google"
                    st.session_state.db_instance = sheets_db
                else:
                    st.session_state.db_backend = "local"
                    st.session_state.db_instance = LocalDB()
            except Exception as e:
                print(f"Failed to initialize Google Sheets database: {e}")
                st.session_state.db_backend = "local"
                st.session_state.db_instance = LocalDB()
        else:
            st.session_state.db_backend = "local"
            st.session_state.db_instance = LocalDB()
            
    return st.session_state.db_instance

def get_db_mode():
    """Return friendly name of current DB mode"""
    backend = st.session_state.get("db_backend", "local")
    return "Cloud (Google Sheets)" if backend == "google" else "Local/Offline"
