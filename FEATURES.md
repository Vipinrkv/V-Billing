# V-Billings - Application Features & User Interface Guide 💼

## 📱 Mobile & Offline Architecture

- **Native App UI**: Responsive KivyMD Material Design interface tailored for mobile and desktop screens.
- **Offline-First File Storage**: All invoices, custom item lines, and header details save immediately to local file storage (`v_billings_data.json`).
- **Non-Blocking Background Cloud Sync**: Syncs unsynced invoices to Google Sheets asynchronously in a background thread when online.

---

## 📊 Overview / Dashboard Screen

- **Enterprise Account Box**: Displays business name, proprietor details, contact numbers, and storage status.
- **Metric Summary Cards**:
  - **Invoices**: Total count of invoices created.
  - **Total Revenue**: Sum of billed amounts in INR.
  - **Pending Sync**: Real-time counter of offline invoices pending upload to Google Sheets.
- **Quick Action Bar**: "Sync Cloud" button to trigger manual cloud sync.
- **Recent Invoices History**: Structured horizontal card view with status indicators (🟢 Synced vs 🟠 Offline) and single-tap **`👁️ View`** modal dialog opener.

---

## 📝 Create Invoice Screen

- **Customer Details**:
  - Auto-generated or custom Invoice Number (e.g., `INV-20260731...`) with leading icons (`account-outline`, `phone-outline`, `file-document-outline`).
  - Customer Name & Contact Phone Number
  - Notes / Special Payment instructions
- **Dynamic Line Item Manager**:
  - Add (+) and Remove (-) line items dynamically.
  - Categorization: Kitchen, Bedroom 1, Bedroom 2, Other.
  - Item Description & Measurement Remarks (e.g., `10.5 X 1.5 X 2no. = 31.5sqft`).
  - Price per item (₹).
  - Real-time Total Amount calculation.
- **Save Action**: Saves locally to file and initiates background cloud sync.

---

## 👁️ Review & Search Invoices Screen

- **Search Bar**: Live search by Customer Name, Invoice Number, or Phone Number.
- **Status Filter Tabs**: Filter by `All`, `Offline`, or `Synced`.
- **Item Cards**: Structured invoice cards with real-time status badges.
- **Action Buttons**:
  - **View**: Opens full modal dialog with complete line items breakdown table.
  - **Export PDF**: Generates a printable PDF invoice file directly in `invoices/`.
  - **Sync**: Syncs individual unsynced invoice to Google Sheets.

---

## ⚙️ Settings & Sync Screen

- **Storage & Cloud Status Card**: Displays local file DB status and Google Sheets API credential verification.
- **Official Bill Header Configuration**:
  - Top Header Text / Mantra (e.g., `|| Shree Ganeshay Namaha ||`)
  - Proprietor Name(s) & Contact Numbers
  - Taglines & Business Address
- **Database Maintenance**: Verify & repair local file data structure.

---

## 💡 Next Updates Suggestions & Future Roadmap

- 🖨️ **Direct Bluetooth / Thermal Receipt Printing (ESC/POS)**
- 📲 **WhatsApp One-Click Invoice Sharing (`https://wa.me/`)**
- 📊 **Visual Monthly Revenue Analytics & Category Charts**
- 💾 **Automated Excel / CSV Data Export**
- 🔔 **Outstanding Payment & Due Date Tracker**
