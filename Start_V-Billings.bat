@echo off
title V-Billings - One Click Start
cd /d "%~dp0"
echo ===========================================
echo        Starting V-Billings App...
echo ===========================================
echo.

if not exist venv\Scripts\python.exe (
    echo [!] Virtual environment not found. Setting up now...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
)

echo [*] Launching Streamlit server...
start "" "http://localhost:8501"
".\venv\Scripts\python.exe" -m streamlit run app.py

pause
