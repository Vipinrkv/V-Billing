# tests/test_database.py
import os
import json
import pytest
from unittest.mock import MagicMock, patch
from utils.local_db import LocalDB

# Use a temporary file for testing LocalDB
TEST_DB_FILE = ".test_demo_data.json"

@pytest.fixture
def temp_local_db():
    # Patch LOCAL_DATA_FILE in local_db module
    with patch("utils.local_db.LOCAL_DATA_FILE", TEST_DB_FILE):
        # Clean up any existing test db
        if os.path.exists(TEST_DB_FILE):
            os.remove(TEST_DB_FILE)
            
        db = LocalDB(data_file=TEST_DB_FILE)
        yield db
        
        # Clean up after test
        if os.path.exists(TEST_DB_FILE):
            os.remove(TEST_DB_FILE)

def test_local_db_init(temp_local_db):
    assert "users" in temp_local_db.data
    assert "bills" in temp_local_db.data
    assert temp_local_db.authenticate() is True
    assert temp_local_db.create_or_get_spreadsheet("test") is None

def test_local_db_user_operations(temp_local_db):
    email = "test@example.com"
    name = "Test User"
    business = "Test Business"
    pw_hash = "some_sha_hash"
    
    # User shouldn't exist initially
    assert temp_local_db.user_exists(email) is False
    assert temp_local_db.get_user(email) is None
    
    # Add user
    assert temp_local_db.add_user(email=email, password_hash=pw_hash, business_name=business, full_name=name) is True
    
    # User should now exist
    assert temp_local_db.user_exists(email) is True
    user = temp_local_db.get_user(email)
    assert user is not None
    assert user["email"] == email
    assert user["full_name"] == name
    assert user["business_name"] == business
    assert user["password_hash"] == pw_hash
    
    # Update last login
    assert temp_local_db.update_user_last_login(email) is True
    
    # Non-existent user
    assert temp_local_db.get_user("fake@example.com") is None
    assert temp_local_db.update_user_last_login("fake@example.com") is False

def test_local_db_bill_operations(temp_local_db):
    user_email = "owner@example.com"
    bill_id = "uuid-1234"
    bill_num = "INV-001"
    client = "Client Smith"
    client_email = "smith@example.com"
    amount = 500.00
    desc = "Consulting work"
    due_date = "2026-07-01"
    items_json = '[]'
    
    # Should be empty initially
    assert temp_local_db.get_user_bills(user_email) == []
    
    # Add bill
    assert temp_local_db.add_bill(
        bill_id, user_email, bill_num, client, client_email,
        amount, desc, due_date, items_json
    ) is True
    
    # Retrieve bill
    bills = temp_local_db.get_user_bills(user_email)
    assert len(bills) == 1
    bill = bills[0]
    assert bill["Bill ID"] == bill_id
    assert bill["User Email"] == user_email
    assert bill["Bill Number"] == bill_num
    assert bill["Client Name"] == client
    # Both keys should be present
    assert bill["Client Contact/Email"] == client_email
    assert bill["Client Email"] == client_email
    assert bill["Amount"] == "500.0"
    assert bill["Status"] == "Active"
    
    # Other users should have empty bills
    assert temp_local_db.get_user_bills("other@example.com") == []
