# V-Billings - Vishwakarma Enterprises Billing Portal 💼✨

A high-performance, mobile-friendly, **100% offline-first** billing and invoice management application for **Vishwakarma Enterprises** built with **Python, Kivy, and KivyMD**. Features automatic background **Google Sheets synchronization**, **local PDF invoice generation**, and **zero external web server reliance**.

---

## 🌟 Key Capabilities

- 📱 **Mobile-Friendly Material Design (KivyMD)**: Modern UI designed for touchscreens and desktop screens alike using a Dark Stellar palette (Cyan `#00E5FF`, Light Blue `#0066FF`, Dark Navy `#030712`).
- ⚡ **100% Offline-First Data Storage**: Saves invoices, customer data, dynamic item lists, and business header settings directly to local file storage (`v_billings_data.json`). Runs completely standalone without internet connection or external servers.
- ☁️ **Background Google Sheets Cloud Sync**: Automatically uploads unsynced offline invoices to Google Sheets in a non-blocking background thread when an internet connection is available.
- 📝 **Dynamic Furniture Line Items & Measurements**: Custom line item entry supporting categories (Kitchen, Bedroom 1, Bedroom 2, Other), length/width/depth measurement remarks (e.g. `10.5 X 1.5 X 2no. = 31.5sqft`), and real-time total calculations in INR (₹).
- 🖨️ **Local PDF Invoice Generation**: Generates official print-ready PDF invoices using ReportLab stored in the local `invoices/` directory. Includes company header logo, customer info, itemized table, total summary, and signature block.
- ⚙️ **Official Business Header Customization**: Configurable proprietor names (Ramkishor Vishwakarma), contact numbers (9096656918 / 9075930480), taglines, address, and header mantras (`|| Shree Ganeshay Namaha ||`).

---

## 📱 Navigation & App Screens

```text
┌────────────────────────────────────────────────────────┐
│             Vishwakarma Enterprises                    │
│             Billing & Invoice Portal                   │
├────────────────────────────────────────────────────────┤
│ [📊 Overview] [📝 Create Bill] [👁️ Review] [⚙️ Settings]│
└────────────────────────────────────────────────────────┘
```

1. **📊 Overview / Dashboard Screen**:
   - Total Invoice count, Total Billed Revenue, and Offline Pending Sync counter.
   - Quick action button for manual cloud synchronization.
   - Recent Invoices list with live status indicators (🟢 Synced vs 🟠 Offline Saved).

2. **📝 Create Bill Screen**:
   - Customer details input (Name, Contact Phone Number, Invoice Date, Special Notes).
   - Dynamic line items manager: Add (+ Item) and Remove (🗑️) item rows.
   - Dynamic item fields: Category, Item Description, Measurement Remark, Price (₹).
   - Real-time Total calculation.
   - Action: **"💾 Save Invoice (Offline & Sync)"**.

3. **👁️ Review & Search Screen**:
   - Search bar (filter by Customer Name, Invoice Number, or Phone Number).
   - Filter tabs: `All`, `Offline`, `Synced`.
   - Action buttons per invoice: **"Export PDF"** & **"Sync Now"**.

4. **⚙️ Settings & Sync Manager Screen**:
   - System Storage Mode & Google Sheets credential status.
   - Unsynced queue counter & manual cloud sync trigger.
   - Official Header Details customization form.
   - Storage verification and repair tools.

---

## 📂 Project Directory Structure

```text
V-Billings/
├── main.py                     # Main KivyMD application entry point
├── app.py                      # Application launcher script
├── requirements.txt            # Python dependencies (Kivy, KivyMD, ReportLab, gspread)
├── credentials.json            # Optional Google Sheets API service account key
├── v_billings_data.json        # Offline file database (JSON format)
├── Start_V-Billings.bat        # One-click Windows batch launcher
├── run.bat                     # Windows batch runner with auto-dependency check
├── run.ps1                     # PowerShell runner
│
├── ui/                         # KivyMD User Interface Screens
│   ├── dashboard_screen.py     # Overview screen & metric cards
│   ├── create_bill_screen.py    # Form for adding invoices & line items
│   ├── review_bills_screen.py   # Searchable invoice history & PDF exporter
│   └── settings_screen.py      # Enterprise header details & sync manager
│
├── utils/                      # Core Logic & Backend Services
│   ├── local_db.py             # Offline JSON file storage repository
│   ├── sync_service.py         # Non-blocking background thread sync service
│   ├── database.py             # Google Sheets API client (gspread)
│   ├── db_factory.py           # Database provider
│   └── billing.py              # Local ReportLab PDF generator
│
├── invoices/                   # Generated PDF invoice files
├── assets/                     # App logo & signature graphics
├── fonts/                      # DejaVu TrueType Unicode fonts
└── tests/                      # Verification and unit test suite
```

---

## 🚀 Installation & Quick Start

### Prerequisites
- Python 3.8 to 3.11
- Windows / macOS / Linux

### Step 1: Clone / Navigate to Project Directory
```powershell
cd "c:\Users\Vipin\OneDrive\Desktop\WebAplications\V-Billings"
```

### Step 2: Set Up Virtual Environment & Install Dependencies
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
.\venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### Step 3: Launch Application

#### Option A: One-Click Launcher (Recommended)
Double-click **`Start_V-Billings.bat`** in File Explorer.

#### Option B: Command Line
```powershell
python main.py
```

---

## ☁️ Google Sheets Synchronization (Optional)

1. Create a Service Account in [Google Cloud Console](https://console.cloud.google.com/) and enable the **Google Sheets API** & **Google Drive API**.
2. Download the JSON key file, rename it to `credentials.json`, and place it in the project root directory.
3. Open or create a Google Sheet named **`V-Billings-DB`** and share it with the service account email.
4. When online, click **"Sync Cloud"** inside the app or let the automatic background sync upload offline invoices seamlessly!

---

## 🔧 Troubleshooting

### Missing Kivy / KivyMD Module
If `ModuleNotFoundError: No module named 'kivy'` appears when running `main.py`, launch using `Start_V-Billings.bat`. It automatically detects missing packages and installs them into the `venv` virtual environment.

### PostgreSQL TLS CA Bundle Error
If `pip` throws `Could not find a suitable TLS CA certificate bundle, invalid path: PostgreSQL\...\ca-bundle.crt`:
The batch scripts `Start_V-Billings.bat` and `run.bat` automatically fix invalid `CURL_CA_BUNDLE` environment variables using `certifi`.

---

## 🧪 Testing

Run the offline database and PDF generator unit tests:
```powershell
.\venv\Scripts\python.exe tests/test_offline_and_sync.py
```

---

## 📦 Android APK Releases & Version History

Pre-compiled Android APK binaries (`V-Billing.apk`) are located in the repository root directory.

| Version | Release Date | Target OS | Key Enhancements & Changes |
| :--- | :--- | :--- | :--- |
| **`v1.0.0`** | July 2026 | Android 7.0+ (API 24+) | Initial migration from Streamlit web app to KivyMD native Android. Offline JSON saving & ReportLab PDF generator. |
| **`v1.1.0`** | July 2026 | Android 7.0+ (API 24+) | Mobile screen auto-scaling & exact 8-hex color theme integration (`#0D47A1`, `#2196F3`, `#90CAF9`, `#E3F2FD`, `#2C5EAD`, `#1591DC`, `#4BB8FA`, `#C4E2F5`). |
| **`v1.2.0`** | July 2026 | Android 7.0+ (API 24+) | **Bi-Directional Cloud Sync** (Push & Pull from Google Sheets), **Full Invoice Details Modal Viewer**, **Structured Recent Invoices**, **Leading Input Field Icons**, and **Auto-Refreshing Tab Navigation**. |
| **`v1.7.0`** *(Current)* | August 2026 | Android 7.0+ (API 24+) | **Multiple Subtractive Rows Support** (unlimited advances, discounts, and deductions across Web & Android App, Kivy Desktop, and PDF generators), updated Canvas & ReportLab drawing, and Google Sheets synchronization. |

### 🛠️ Building APK from Source
To build the latest APK locally using Gradle:
```powershell
python build_apk.py
```

---

## 💡 Next Updates Suggestions & Future Roadmap

Here are recommended features and enhancements for future application releases (**v1.3+**):

1. 🖨️ **Direct Bluetooth / Thermal Receipt Printing (ESC/POS)**:
   - Print instant receipts directly to 2-inch and 3-inch wireless Bluetooth thermal handheld printers without needing to save or open PDF files first.
2. 📲 **WhatsApp One-Click Invoice Sharing**:
   - Add a direct "Share via WhatsApp" button on invoice cards to send instant PDF links or itemized text billing summaries to the customer's mobile number (`https://wa.me/`).
3. 📊 **Visual Monthly Revenue Analytics & Category Charts**:
   - Interactive charts showing revenue trends over time, top furniture categories (Kitchen vs Bedroom vs Custom Furniture), and payment status metrics.
4. 💾 **Automated Excel / CSV Data Export**:
   - One-click export of complete billing records to CSV / Excel format for tax filing (GST) and accounting tools.
5. 🔔 **Outstanding Payment & Due Date Tracker**:
   - Track payment status (Paid, Partial, Outstanding) with automatic follow-up notification reminders for unpaid invoices.

---

## 📜 License & Business Contact

Developed for **Vishwakarma Enterprises**  
**Proprietor:** Ramkishor Vishwakarma  
**Phone:** 📞 9096656918 / 9075930480  
**Address:** Sr. No. 48/13/3, Shrinagar, Opp. Sajangad Transformer, Rahatani Road, Rahatani, Pune - 411017  
