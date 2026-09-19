import pytest
from io import BytesIO
from utils.billing import generate_pdf_bill
from utils.local_db import LocalDB

def test_subtractive_pdf_generation():
    bill_data = {
        "Bill ID": "uuid-test-sub",
        "User Email": "owner@example.com",
        "Bill Number": "INV-SUB-001",
        "Client Name": "Ramesh Dhonde",
        "Client Contact/Email": "9922448984",
        "Client Email": "9922448984",
        "Amount": "44250.00",
        "subtractive_label": "Advance Paid",
        "subtractive_amount": 5000.0,
        "Description": "Test subtractive row",
        "Created Date": "2026-08-17T12:00:00",
        "Due Date": "2026-09-17",
        "Status": "Active",
        "Items JSON": '[{"category": "Furniture", "description": "Laminate", "remark": "1800 X 4", "price": 7200.0, "amount": 7200.0}, {"category": "Furniture", "description": "Labour charge", "remark": "", "price": 42050.0, "amount": 42050.0}]'
    }
    
    pdf_buffer = generate_pdf_bill(bill_data, "Vishwakarma Enterprises", "owner@example.com")
    assert isinstance(pdf_buffer, BytesIO)
    content = pdf_buffer.getvalue()
    assert content.startswith(b"%PDF-")

import os

def test_local_db_add_and_update_bill():
    test_file = "test_subtractive_data.json"
    if os.path.exists(test_file):
        os.remove(test_file)

    db = LocalDB(data_file=test_file)
    test_id = "test-edit-id-999"
    db.add_bill(
        bill_id=test_id,
        user_email="test@example.com",
        bill_number="INV-999",
        client_name="Initial Client",
        client_email="9999999999",
        amount=1000.0,
        description="Original Note",
        due_date="2026-09-01",
        items_json='[{"description": "Item A", "price": 1000.0}]',
        subtractive_label="",
        subtractive_amount=0.0
    )

    # Verify added
    user_bills = db.get_user_bills("test@example.com")
    found = [b for b in user_bills if b.get('Bill ID') == test_id]
    assert len(found) == 1
    assert found[0]['Client Name'] == "Initial Client"

    # Update bill
    updated = db.update_bill(
        bill_id=test_id,
        client_name="Updated Client",
        amount=800.0,
        subtractive_label="Discount",
        subtractive_amount=200.0
    )
    assert updated is True

    # Verify updated
    user_bills_after = db.get_user_bills("test@example.com")
    found_after = [b for b in user_bills_after if b.get('Bill ID') == test_id]
    assert len(found_after) == 1
    assert found_after[0]['Client Name'] == "Updated Client"
    assert found_after[0]['subtractive_label'] == "Discount"
    assert found_after[0]['subtractive_amount'] == 200.0
    assert found_after[0]['synced'] is False

    # Test get_saved_customers
    customers = db.get_saved_customers("test@example.com")
    assert len(customers) == 1
    assert customers[0]['name'] == "Updated Client"
    assert customers[0]['phone'] == "9999999999"

    if os.path.exists(test_file):
        os.remove(test_file)

def test_multiple_subtractive_pdf_generation():
    bill_data = {
        "Bill ID": "uuid-multi-sub",
        "User Email": "owner@example.com",
        "Bill Number": "INV-MULTI-001",
        "Client Name": "Mahesh Sharma",
        "Client Contact/Email": "9876543210",
        "Amount": "39250.00",
        "subtractive_rows": [
            {"label": "Advance Paid", "amount": 5000.0},
            {"label": "Diwali Festival Discount", "amount": 1000.0},
            {"label": "Transportation Waiver", "amount": 500.0}
        ],
        "Description": "Invoice with multiple deductions",
        "Created Date": "2026-08-18T10:00:00",
        "Due Date": "2026-09-18",
        "Status": "Active",
        "Items JSON": '[{"category": "Hall", "description": "Sofa Set 3+1+1", "remark": "Teak Wood", "price": 45750.0, "amount": 45750.0}]'
    }

    pdf_buffer = generate_pdf_bill(bill_data, "Vishwakarma Enterprises", "owner@example.com")
    assert isinstance(pdf_buffer, BytesIO)
    content = pdf_buffer.getvalue()
    assert content.startswith(b"%PDF-")
    assert len(content) > 1000

def test_local_db_multiple_subtractive_rows():
    test_file = "test_multi_sub_data.json"
    if os.path.exists(test_file):
        os.remove(test_file)

    db = LocalDB(data_file=test_file)
    test_id = "test-multi-sub-id-101"
    sub_rows = [
        {"label": "Advance Token", "amount": 3000.0},
        {"label": "Special Discount", "amount": 500.0}
    ]

    db.add_bill(
        bill_id=test_id,
        user_email="craftsman@example.com",
        bill_number="INV-MULTI-101",
        client_name="Kiran Patil",
        client_email="8888888888",
        amount=6500.0,
        description="Multi-row test bill",
        due_date="2026-09-30",
        items_json='[{"description": "Dining Table", "price": 10000.0}]',
        subtractive_rows=sub_rows
    )

    # Verify added with multiple rows
    user_bills = db.get_user_bills("craftsman@example.com")
    found = [b for b in user_bills if b.get('Bill ID') == test_id]
    assert len(found) == 1
    bill = found[0]
    assert len(bill['subtractive_rows']) == 2
    assert bill['subtractive_amount'] == 3500.0
    assert "Advance Token" in bill['subtractive_label']
    assert "Special Discount" in bill['subtractive_label']

    # Update with an additional deduction row
    updated_rows = [
        {"label": "Advance Token", "amount": 3000.0},
        {"label": "Special Discount", "amount": 500.0},
        {"label": "Damaged Part Rebate", "amount": 200.0}
    ]
    updated = db.update_bill(
        bill_id=test_id,
        amount=6300.0,
        subtractive_rows=updated_rows
    )
    assert updated is True

    # Verify updated
    user_bills_after = db.get_user_bills("craftsman@example.com")
    found_after = [b for b in user_bills_after if b.get('Bill ID') == test_id]
    assert len(found_after) == 1
    updated_bill = found_after[0]
    assert len(updated_bill['subtractive_rows']) == 3
    assert updated_bill['subtractive_amount'] == 3700.0
    assert updated_bill['Amount'] == "6300.0"
    assert "Damaged Part Rebate" in updated_bill['subtractive_label']

    if os.path.exists(test_file):
        os.remove(test_file)

