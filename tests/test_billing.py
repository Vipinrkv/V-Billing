# tests/test_billing.py
import pytest
from io import BytesIO
from utils.billing import generate_pdf_bill

def test_generate_pdf_bill():
    bill_data = {
        "Bill ID": "uuid-1234",
        "User Email": "owner@example.com",
        "Bill Number": "INV-001",
        "Client Name": "John Client",
        "Client Contact/Email": "client@example.com",
        "Client Email": "client@example.com",
        "Amount": "1250.00",
        "Description": "Test note",
        "Created Date": "2026-06-11T12:00:00",
        "Due Date": "2026-07-11",
        "Status": "Active",
        "Items JSON": '[{"description": "Item 1", "length": 2.0, "width": 3.0, "depth": 1.0, "size": 6.0, "quantity": 1, "rate": 100.0, "amount": 600.0}, {"description": "Item 2", "length": 1.0, "width": 1.0, "depth": 1.0, "size": 1.0, "quantity": 5, "rate": 130.0, "amount": 650.0}]'
    }
    
    business_name = "My Business"
    user_email = "owner@example.com"
    
    # Test generation with default config
    pdf_buffer = generate_pdf_bill(bill_data, business_name, user_email)
    
    assert isinstance(pdf_buffer, BytesIO)
    pdf_content = pdf_buffer.getvalue()
    
    # Check PDF header signature
    assert pdf_content.startswith(b"%PDF-")
    
    # Test generation with custom column visibility
    col_config = {
        "length": True,
        "width": False,
        "depth": False,
        "size": True,
        "quantity": True,
        "rate": True
    }
    pdf_buffer_custom = generate_pdf_bill(bill_data, business_name, user_email, column_config=col_config)
    assert isinstance(pdf_buffer_custom, BytesIO)
    assert pdf_buffer_custom.getvalue().startswith(b"%PDF-")
