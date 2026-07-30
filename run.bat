@echo off
title V-Billings Launcher
echo ====================================
echo   Starting V-Billings Application
echo ====================================
echo.
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    streamlit run app.py
) else (
    echo Error: Virtual environment not found! Please run setup.bat first.
    pause
)
