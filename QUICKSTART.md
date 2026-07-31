# V-Billings Quick Start Guide ⚡

Get your **Vishwakarma Enterprises Billing App** running in under 3 minutes!

---

## 🚀 Quick Launch

### 1. Open Terminal / Folder
Navigate to the project root:
```powershell
cd "c:\Users\Vipin\OneDrive\Desktop\WebAplications\V-Billings"
```

### 2. Set Up Virtual Environment & Dependencies
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Start the App
Double-click **`Start_V-Billings.bat`** or run:
```powershell
python main.py
```

The application window will launch instantly!

---

## 📱 How to Use

### 1. Create Invoice (Offline Mode)
- Tap the **Create Bill** tab.
- Enter Customer Name, Contact Number, and Notes.
- Add line items (Category, Description, Measurements/Remark, and Price).
- Click **"💾 Save Invoice (Offline & Sync)"**.
- Your invoice is saved locally to `v_billings_data.json` immediately with a PDF pre-generated in `invoices/`.

### 2. View & Export Invoices
- Tap the **Review** tab.
- Search by Customer Name or Invoice Number.
- Filter by `All`, `Offline`, or `Synced`.
- Click **"Export PDF"** to create a printable PDF invoice file.

### 3. Background Cloud Sync to Google Sheets
- If you have `credentials.json` placed in the root directory, tap **"Sync Cloud"** or **"Sync All Unsynced Bills Now"** in Settings.
- The app syncs in a non-blocking background thread while keeping the app fast and offline-capable!
