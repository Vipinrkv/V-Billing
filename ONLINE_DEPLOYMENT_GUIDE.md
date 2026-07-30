# 🌐 How to Upload & Host V-Billings Online (Step-by-Step Guide)

This guide provides the simplest, 100% free methods to deploy **Vishwakarma Enterprises Billing Portal** online so you can access it from any phone, laptop, or computer anywhere in the world!

---

## 🚀 Option 1: Streamlit Community Cloud (Recommended & 100% Free)

Streamlit Community Cloud is the easiest, fastest way to host this app for free with automatic HTTPS security.

### Step 1: Upload Your Code to GitHub

1. Go to [GitHub.com](https://github.com/) and log in (or create a free account).
2. Click **New Repository** (plus icon in top right).
3. Name your repository: `V-Billings`
4. Set visibility to **Private** or **Public**.
5. Do NOT check "Initialize with a README" (your repository already has files). Click **Create Repository**.
6. Open PowerShell in your project folder (`c:\Users\Vipin\OneDrive\Desktop\WebAplications\V-Billings`) and run:

```bash
git init
git add .
git commit -m "Initial commit of Vishwakarma Enterprises Billing Portal"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_USERNAME/V-Billings.git
git push -u origin main
```

*(Replace `YOUR_GITHUB_USERNAME` with your actual GitHub handle).*

---

### Step 2: Deploy on Streamlit Cloud

1. Visit [share.streamlit.io](https://share.streamlit.io/) and log in with your GitHub account.
2. Click **Create app** (or **New app**).
3. Fill in the deployment details:
   - **Repository:** `YOUR_GITHUB_USERNAME/V-Billings`
   - **Branch:** `main`
   - **Main file path:** `app.py`
   - **App URL (optional):** e.g., `vishwakarma-billings`
4. Click **Advanced settings...** or **Secrets** before deploying:
   - Paste the contents of your `credentials.json` file under `GOOGLE_CREDENTIALS_JSON`:

```toml
GOOGLE_CREDENTIALS_JSON = '''
{
  "type": "service_account",
  "project_id": "vipinrkv-76608",
  "private_key_id": "f1bc72509303b3e245cb084a4cf4e245bea6a272",
  ... (copy entire credentials.json text here)
}
'''
```

5. Click **Deploy!**

Within 1-2 minutes, your website will be live at:
`https://vishwakarma-billings.streamlit.app` 🚀

---

## 🌩️ Option 2: Render.com (Alternative Free Hosting)

If you prefer Render.com:

1. Create a free account on [Render.com](https://render.com/).
2. Click **New +** → **Web Service**.
3. Connect your GitHub repository `V-Billings`.
4. Configure settings:
   - **Name:** `vishwakarma-billings`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
5. Under **Environment Variables**:
   - Add Key: `GOOGLE_CREDENTIALS_JSON`
   - Add Value: *(Paste your entire `credentials.json` text)*
6. Click **Create Web Service**.

---

## 🔒 Security Checklist for Online Deployment

- ✅ **Never commit `credentials.json` directly to public GitHub repositories!** Always keep `credentials.json` in `.gitignore` and add its content into Streamlit Secrets or Environment Variables.
- ✅ **Google Sheet Sharing:** Ensure your Google Sheet (`V-Billings-DB`) remains shared with your service account email (`v-billing@vipinrkv-76608.iam.gserviceaccount.com`) so cloud servers can read & write data seamlessly.
