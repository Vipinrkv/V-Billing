Write-Host "====================================" -ForegroundColor Cyan
Write-Host "   Starting V-Billings Application   " -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan

$pythonPath = ".\venv\Scripts\python.exe"

if (Test-Path $pythonPath) {
    & $pythonPath -m streamlit run app.py
} else {
    Write-Host "Error: Virtual environment not found in .\venv!" -ForegroundColor Red
    Write-Host "Please run setup.bat first or set up Python venv." -ForegroundColor Yellow
}
