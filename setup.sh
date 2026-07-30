#!/bin/bash

# V-Billings Setup Script for macOS/Linux

echo ""
echo "===================================="
echo "   V-Billings Installation Script"
echo "===================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

echo "Python found: $(python3 --version)"
echo ""

echo "[1/4] Creating virtual environment..."
python3 -m venv venv

echo "[2/4] Activating virtual environment..."
source venv/bin/activate

echo "[3/4] Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "===================================="
echo "   Installation Complete!"
echo "===================================="
echo ""
echo "Next steps:"
echo "1. Get Google API credentials:"
echo "   - Visit: https://console.cloud.google.com/"
echo "   - Create a Service Account"
echo "   - Download JSON credentials"
echo "   - Save as 'credentials.json' in this folder"
echo ""
echo "2. Run the application:"
echo "   streamlit run app.py"
echo ""
echo "3. Access at: http://localhost:8501"
echo ""
