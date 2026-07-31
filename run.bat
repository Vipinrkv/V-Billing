@echo off
setlocal enabledelayedexpansion
title V-Billings Launcher
cd /d "%~dp0"

echo ====================================
echo   Starting V-Billings Application
echo ====================================
echo.

if not exist "venv\Scripts\python.exe" (
    echo Error: Virtual environment not found in .\venv!
    pause
    exit /b 1
)

".\venv\Scripts\python.exe" main.py

if errorlevel 1 (
    echo.
    echo [!] Application exited with code %errorlevel%.
    pause
)
