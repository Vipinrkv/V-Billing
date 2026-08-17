# tests/test_offline_and_sync.py
import os
import sys
import json
import uuid

# Ensure root project directory is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.local_db import LocalDB
from utils.sync_service import SyncService
from utils.billing import save_pdf_to_file

def test_offline_saving_and_sync():
    print("[1] Initializing LocalDB...")
    test_file = "test_v_billings_data.json"
    if os.path.exists(test_file):
        os.remove(test_file)

    db = LocalDB(data_file=test_file)

    # Test adding bill offline
    test_bill_id = str(uuid.uuid4())
    items = [
        {"category": "Kitchen", "description": "Loft Frame", "remark": "10 X 2 = 20sqft", "price": 5000.0, "amount": 5000.0},
        {"category": "Bedroom", "description": "Wardrobe Door", "remark": "6 X 3 = 18sqft", "price": 12000.0, "amount": 12000.0}
    ]

    print("[2] Adding offline bill to LocalDB...")
    success = db.add_bill(
        bill_id=test_bill_id,
        user_email="info@vishwakarmaenterprises.com",
        bill_number="INV-TEST-001",
        client_name="Test Customer",
        client_email="9876543210",
        amount=17000.0,
        description="Test bill for verification",
        due_date="30-08-2026",
        items_json=json.dumps(items),
        synced=False
    )

    assert success, "Failed to add bill to LocalDB"

    # Verify bill saved to file
    bills = db.get_user_bills("info@vishwakarmaenterprises.com")
    assert len(bills) == 1, "Bill count should be 1"
    assert bills[0]["synced"] is False, "Bill should be unsynced initially"

    unsynced = db.get_unsynced_bills("info@vishwakarmaenterprises.com")
    assert len(unsynced) == 1, "Unsynced count should be 1"

    # Test local PDF generation
    print("[3] Testing local PDF generation...")
    pdf_path = save_pdf_to_file(bills[0], output_path="invoices/INV_TEST_001.pdf")
    assert os.path.exists(pdf_path), f"PDF file should exist at {pdf_path}"
    assert os.path.getsize(pdf_path) > 0, "PDF file should not be empty"
    print(f"    [OK] PDF created successfully at {pdf_path}")

    # Test marking bill as synced
    print("[4] Testing mark_as_synced...")
    db.mark_as_synced(test_bill_id)
    bills_after = db.get_user_bills("info@vishwakarmaenterprises.com")
    assert bills_after[0]["synced"] is True, "Bill synced flag should now be True"
    assert len(db.get_unsynced_bills("info@vishwakarmaenterprises.com")) == 0, "Unsynced count should now be 0"

    # Clean up test file
    if os.path.exists(test_file):
        os.remove(test_file)

    print("\n[SUCCESS] All offline storage and sync logic tests passed successfully!")

if __name__ == "__main__":
    test_offline_saving_and_sync()
