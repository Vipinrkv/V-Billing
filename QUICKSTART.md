# V-Billings Quick Start Guide ⚡

Get your billing system running in 10 minutes!

## 🚀 Super Quick Start (5 minutes)

### For Testing WITHOUT Google Sheets (Demo Mode)

1. **Open PowerShell/Terminal**
   Navigate to the project folder:

   ```powershell
   cd "c:\Users\Vipin\OneDrive\Desktop\WebAplications\V-Billings"
   ```

2. **Create Virtual Environment**

   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install Dependencies**

   ```powershell
   pip install -r requirements.txt
   ```

4. **Run the App**

   - **Using PowerShell launcher:**
     ```powershell
     .\run.ps1
     ```
   - **Or direct Python module run:**
     ```powershell
     .\venv\Scripts\python.exe -m streamlit run app.py
     ```

5. **Test Registration**
   - Browser opens to `http://localhost:8501`
   - Click "Register"
   - Fill in test details:
     - Email: `test@example.com`
     - Full Name: `Test User`
     - Business: `Test Business`
     - Password: `Test123`
   - Click Register
   - Now click Login with same credentials

6. **Try Features**
   - Create a bill
   - View dashboard
   - Download PDF
   - Logout

✅ **Done!** The app is running locally with local file storage.

---

## 🔐 Full Setup WITH Google Sheets (Production)

### Step 1: Get Google API Credentials (3 minutes)

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/
   - Sign in with your Google account

2. **Create Project**
   - Click project dropdown → "New Project"
   - Name it "V-Billings"
   - Click Create

3. **Enable APIs**
   - Search for "Google Sheets API" → Enable
   - Search for "Google Drive API" → Enable

4. **Create Service Account**
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "Service Account"
   - Fill details:
     - Service Account Name: `v-billings`
     - Click "Create and Continue"
   - Skip optional steps
   - Click "Create Key" → "JSON"
   - JSON file downloads

5. **Save Credentials File**
   - Rename file to `credentials.json`
   - Copy to your project root folder:
     ```
     c:\Users\Vipin\OneDrive\Desktop\WebAplications\V-Billings\credentials.json
     ```

✅ **Google Setup Complete!**

### Step 2: Share Google Sheet

1. **Create Google Sheet**
   - Visit: https://sheets.google.com/
   - Create new sheet named "V-Billings-DB"

2. **Get Service Account Email**
   - Open `credentials.json` in your editor
   - Find the `client_email` value
   - Copy it (looks like: `xxx@xxx.iam.gserviceaccount.com`)

3. **Share Sheet**
   - Add the service account email to the Google Sheet
   - Give it "Editor" permissions
   - Click Share

✅ **Google Sheet Setup Complete!**

### Step 3: Run Your App

```powershell
cd "c:\Users\Vipin\OneDrive\Desktop\WebAplications\V-Billings"
venv\Scripts\activate
streamlit run app.py
```

✅ **App Running with Google Sheets!**

---

## 📋 Feature Walkthrough (5 minutes)

### Starting Fresh

1. **Home Page** (First time)
   - Choose "Register"
   - Fill in your info
   - Click Register
   - Now click Login

2. **Dashboard** (After login)
   - See your stats
   - View recent bills (empty first time)

3. **Create Your First Bill**
   - Click "Create Bill" tab
   - Fill in:
     - Bill Number: `INV-001` (auto-filled)
     - Client Name: `John Smith`
     - Client Email: `john@example.com`
     - Amount: `1000`
     - Due Date: Pick a date 30 days out
     - Description: `Consulting Services`
   - Add item:
     - Description: `Consulting - 10 hours`
     - Quantity: `1`
     - Rate: `1000`
   - Click "Create Bill"

4. **Review Your Bill**
   - Click "Review Bills" tab
   - See your bill listed
   - Click to expand and view details

5. **Download as PDF**
   - Click "Download Bill" tab
   - Select your bill
   - Click "Download as PDF"
   - Check your Downloads folder

✅ **All Features Tested!**

---

## 🛠️ Common Commands

### Activate Virtual Environment

```powershell
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### Run App

```powershell
streamlit run app.py
```

### Clear Cache

```powershell
streamlit cache clear
```

### Stop Server

```powershell
# Press Ctrl + C in terminal
```

### Install New Package

```powershell
pip install package-name
```

### See Installed Packages

```powershell
pip list
```

---

## ⚠️ Troubleshooting

### "credentials.json not found"

- ✅ Download credentials.json from Google Cloud
- ✅ Save in root folder (same level as app.py)
- ✅ Restart the app

### "User not found" during login

- ✅ Register first with that email
- ✅ Use exact same email

### "Connection failed"

- ✅ Check credentials.json format
- ✅ Verify service account has sheet access
- ✅ Check internet connection

### Port already in use

- ✅ Change port: `streamlit run app.py --server.port 8502`
- ✅ Or kill process using port 8501

### PDF won't download

- ✅ Make sure bill has items with prices
- ✅ Check that reportlab is installed
- ✅ Try creating bill again

---

## 📱 Testing Accounts

### Test User 1 (Local Testing)

```
Email: test@example.com
Name: Test User
Business: Test Business
Password: Test123
```

### Test User 2

```
Email: demo@demo.com
Name: Demo User
Business: Demo Company
Password: Demo123
```

---

## 🎨 Customization Quick Tips

### Change Theme Colors

Edit `app.py`, find `apply_theme()`, modify:

```python
--primary-blue: #00B8E6;      # Blue
--dark-blue: #001F3F;         # Dark background
```

### Change Welcome Text

Edit `app.py`, find the h1 tag for title

### Change Business Name in Sheets

Edit `utils/database.py` or `utils/auth.py`

---

## 📞 Quick Reference

| Task             | Location                   |
| ---------------- | -------------------------- |
| Change theme     | `app.py` - `apply_theme()` |
| Edit login logic | `utils/auth.py`            |
| Edit dashboard   | `utils/dashboard.py`       |
| Edit database    | `utils/database.py`        |
| Edit PDF         | `utils/billing.py`         |
| Edit styles      | `utils/styles.py`          |

---

## 🎯 Next Steps

After getting comfortable:

1. **Customize** the theme colors to your brand
2. **Add** your company info
3. **Create** sample bills
4. **Share** with team or test users
5. **Deploy** to production (see DEPLOYMENT.md)

---

## ✅ Checklist

- [ ] Python installed
- [ ] Repository downloaded
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] (Optional) Google API credentials set up
- [ ] App running on localhost
- [ ] Can register user
- [ ] Can create bill
- [ ] Can download PDF
- [ ] Ready to customize!

---

## 💡 Pro Tips

✨ **Tip 1:** Use Chrome DevTools (F12) to test responsive design

✨ **Tip 2:** Keep terminal open to see real-time logs

✨ **Tip 3:** For production, use environment variables instead of files

✨ **Tip 4:** Test thoroughly before sharing with users

✨ **Tip 5:** Keep credentials.json in .gitignore always

---

## 🆘 Need Help?

1. **Check README.md** for detailed setup
2. **Check TESTING_GUIDE.md** for test scenarios
3. **Check FEATURES.md** for what each feature does
4. **Check error messages** in the terminal
5. **Check Streamlit docs:** https://docs.streamlit.io/

---

**You're all set! Happy billing! 💼✨**
