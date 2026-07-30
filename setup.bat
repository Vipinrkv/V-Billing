@echo off
REM V-Billings Setup Script for Windows

echo.
echo ====================================
echo   V-Billings Installation Script
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/4] Python found: Creating virtual environment...
python -m venv venv

echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/4] Installing dependencies...
pip install -r requirements.txt

echo.
echo ====================================
echo   Installation Complete!
echo ====================================
echo.
echo Next steps:
echo 1. Get Google API credentials:
echo    - Visit: https://console.cloud.google.com/
echo    - Create a Service Account
echo    - Download JSON credentials
echo    - Save as 'credentials.json' in this folder
echo.
echo 2. Run the application:
echo    streamlit run app.py
echo.
echo 3. Access at: http://localhost:8501
echo.
echo.
pause
