# V-Billings - Professional Billing System

A beautiful, modern billing system built with Python, Streamlit, Google Authentication, and Google Sheets.

## Features

✨ **Key Features:**

- 🔐 User Authentication (Register & Login)
- 📝 Create Professional Bills
- 💰 Track Bill Amounts & Dates
- 📊 Dashboard with Statistics
- 👁️ Review & Filter Bills
- 💾 Download Bills as PDF
- 📱 Responsive Design with Glowing Blue Theme
- 💎 Dark & Light Blue Theme with Glowing Effects

## Project Structure

```
V-Billings/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── credentials.json       # Google API credentials (you need to create this)
├── README.md             # This file
└── utils/
    ├── __init__.py
    ├── auth.py           # Authentication logic
    ├── database.py       # Google Sheets database operations
    ├── dashboard.py      # Dashboard and bill management
    ├── billing.py        # PDF generation
    └── styles.py         # Custom styling and themes
```

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- Google Cloud Project with Sheets API enabled
- Git (optional)

### Step 1: Clone/Download the Project

```bash
cd "c:\Users\Vipin\OneDrive\Desktop\WebAplications\V-Billings"
```

### Step 2: Create Virtual Environment

```bash
# Using venv
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Setup Google Sheets API

1. **Create a Google Cloud Project:**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project
   - Enable the **Google Sheets API** and **Google Drive API**

2. **Create a Service Account:**
   - Go to **APIs & Services** > **Credentials**
   - Click **Create Credentials** > **Service Account**
   - Fill in the details and create
   - Go to the created service account
   - Click **Keys** > **Add Key** > **Create New Key**
   - Choose **JSON** format and download the file

3. **Place Credentials File:**
   - Rename the downloaded JSON file to `credentials.json`
   - Place it in the root directory: `c:\Users\Vipin\OneDrive\Desktop\WebAplications\V-Billings\`

4. **Share Google Sheets with Service Account:**
   - Open the JSON file and copy the `client_email` value
   - Create a new Google Sheet for testing (or use existing)
   - Share it with the service account email with edit permissions
   - Update the spreadsheet name in the app if needed (defaults to "V-Billings-DB")

### Step 5: Run the Application

You can run the app in any of the following ways:

#### Option A: Quick Launchers (Recommended)
- **Double click `run.bat`** in file explorer, OR
- **Run in PowerShell:**
  ```powershell
  .\run.ps1
  ```

#### Option B: Direct PowerShell Command
If `streamlit` is inside your virtual environment and not in your global system PATH, run:
```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```
Or activate the virtual environment first:
```powershell
.\venv\Scripts\Activate.ps1
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

## Usage Guide

### 1. Home Page

- Choose **Login** or **Register** option
- The system features a beautiful glowing blue theme

### 2. Registration

Fill in the following details:

- **Email Address:** Your email (must be valid)
- **Full Name:** Your full name
- **Business Name:** Your company/business name
- **Password:** At least 6 characters (strong recommended)
- **Confirm Password:** Must match the password

### 3. Login

- Use your registered email and password
- You'll be redirected to the dashboard on successful login

### 4. Dashboard Overview

- View total bills, total amount, and active bills
- See recent bills in a list format

### 5. Create Bill

1. Enter bill details:
   - Bill Number (auto-generated or custom)
   - Client Name and Email
   - Total Amount
   - Due Date
   - Description
2. Add bill items with:
   - Item description
   - Quantity
   - Rate per unit
   - Amount (auto-calculated)
3. Click **Create Bill** to save

### 6. Review Bills

- View all your bills in a filterable list
- Filter by status (Active, Paid, Overdue)
- Search by bill number or client name
- Click on a bill to expand and view details
- See itemized breakdown

### 7. Download Bill

1. Select a bill from the dropdown
2. Review the bill preview
3. Click **Download as PDF** to get the PDF file

- PDF includes all bill details, items, and professional formatting

## Customization

### Change Theme Colors

Edit `app.py` and modify the CSS variables in the `apply_theme()` function:

```python
--primary-blue: #00B8E6;      # Change primary color
--dark-blue: #001F3F;         # Change dark background
--light-blue: #87CEEB;        # Change light accent
```

### Change Spreadsheet Name

In `utils/dashboard.py` and `utils/auth.py`, change:

```python
db.create_or_get_spreadsheet("V-Billings-DB")  # Change this name
```

### Modify Bill PDF Layout

Edit `utils/billing.py` to customize the PDF generation, colors, fonts, and layout.

## Troubleshooting

### "Database connection failed"

- ✅ Verify `credentials.json` is in the root directory
- ✅ Check that the service account email has access to the Google Sheet
- ✅ Ensure Google Sheets API is enabled in Google Cloud Console

### "User not found" error

- ✅ Make sure you've registered first before trying to login
- ✅ Use the exact email you registered with

### PDF Download fails

- ✅ Check that reportlab is installed: `pip install reportlab`
- ✅ Ensure bill has valid items with prices

### Port already in use

```bash
streamlit run app.py --server.port 8502
```

## Data Storage

All data is stored in Google Sheets:

- **Users Sheet:** Stores user credentials and profile information
- **Bills Sheet:** Stores bill data, items, and status information

No local database is required! Your data is automatically synced to Google Sheets.

## Security Notes

⚠️ **Important:**

- **Never share** your `credentials.json` file
- **Never commit** it to version control
- Add `credentials.json` to `.gitignore` if using Git
- Passwords are hashed using SHA-256 before storage
- Always use HTTPS in production

## Future Enhancements

Potential features to add:

- 📧 Email bill directly to clients
- 💳 Payment integration
- 📊 Advanced analytics and reports
- 🔔 Email notifications
- 👥 Multi-user team accounts
- 🌍 Multi-currency support
- 📱 Mobile app version

## Support & Issues

If you encounter any issues:

1. Check the terminal for error messages
2. Verify all dependencies are installed
3. Ensure `credentials.json` is properly set up
4. Delete Streamlit cache: `streamlit cache clear`
5. Restart the application

## License

This project is provided as-is for educational and commercial use.

## Version

**V-Billings v1.0**

- Initial release
- Core billing features
- Google Sheets integration
- PDF export
- Dark theme with glowing blue

---

**Happy Billing! 💼✨**
