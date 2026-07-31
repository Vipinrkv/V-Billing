# V-Billings - Project Documentation & Architecture

## 📦 Project Overview

**V-Billings** is a mobile-friendly, offline-first billing application for **Vishwakarma Enterprises** built with **Python**, **Kivy**, and **KivyMD**.

**Version:** 2.0 (Kivy + KivyMD Migration)  
**Status:** Production Ready ✅  
**Architecture:** Offline-First File Storage with Background Cloud Sync  

---

## 📂 Directory Layout

```text
V-Billings/
├── main.py                     # Main application entry point (KivyMD)
├── app.py                      # App launcher script
├── requirements.txt            # Python dependencies (Kivy, KivyMD, ReportLab, gspread)
├── credentials.json            # Google Sheets API service account key (Optional)
├── v_billings_data.json        # Primary offline JSON file storage
├── Start_V-Billings.bat        # One-click Windows launcher
├── run.bat                     # Batch script launcher
├── run.ps1                     # PowerShell launcher
│
├── ui/                         # User Interface Screens (KivyMD)
│   ├── dashboard_screen.py     # Overview & statistics dashboard
│   ├── create_bill_screen.py    # Form for adding invoices and line items
│   ├── review_bills_screen.py   # Searchable invoice history & PDF exporter
│   └── settings_screen.py      # Header configuration & sync manager
│
├── utils/                      # Utilities & Backend Package
│   ├── local_db.py             # Offline JSON file storage repository
│   ├── sync_service.py         # Non-blocking background thread sync to Google Sheets
│   ├── database.py             # Google Sheets API client (gspread)
│   ├── db_factory.py           # Database provider
│   └── billing.py              # Local ReportLab PDF generator
│
├── invoices/                   # Saved PDF invoices
├── assets/                     # Logos & signature graphics
├── fonts/                      # DejaVu TrueType Unicode fonts
└── tests/                      # Verification and unit test scripts
```

---

## 🛠️ Data Flow & Storage

1. **User Action (Offline)**: User creates an invoice in the `CreateBillScreen`.
2. **Local Persistence**: `LocalDB.add_bill()` writes the invoice immediately to `v_billings_data.json` with `synced=False`.
3. **Local PDF Generation**: `save_pdf_to_file()` renders a PDF invoice file to `invoices/INV-XXX.pdf`.
4. **Background Cloud Sync**: `SyncService.sync_in_background()` checks for Google Credentials and internet connection in a background thread. When online, it uploads unsynced invoices to Google Sheets and marks them `synced=True`.
