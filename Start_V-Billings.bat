@echo off
setlocal enabledelayedexpansion
title V-Billings - Application Launcher
cd /d "%~dp0"

echo ===========================================
echo   Starting V-Billings Mobile App (Kivy)
echo ===========================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo [!] Virtual environment not found in .\venv.
    echo [!] Creating virtual environment now...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

echo [*] Launching V-Billings application window...
".\venv\Scripts\python.exe" main.py

if errorlevel 1 (
    echo.
    echo [!] Application exited with code %errorlevel%.
    pause
)
