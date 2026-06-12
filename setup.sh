#!/bin/bash

set -e  # Exit on any error

echo "════════════════════════════════════════════════════════════════"
echo "  Production API Challenge - Environment Setup"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Check if Python 3 is installed
echo "✓ Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Installing..."
    sudo apt-get update -qq
    sudo apt-get install -y python3
    echo "✓ Python 3 installed successfully"
else
    PYTHON_VERSION=$(python3 --version)
    echo "✓ Found $PYTHON_VERSION"
fi

# Check if pip3 is installed
echo ""
echo "✓ Checking pip installation..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 not found. Installing..."
    sudo apt-get install -y python3-pip
    echo "✓ pip3 installed successfully"
else
    PIP_VERSION=$(pip3 --version)
    echo "✓ Found $PIP_VERSION"
fi

# Install Python dependencies
echo ""
echo "✓ Installing Python dependencies..."
pip3 install -q -r requirements.txt

echo ""
echo "✓ Verifying installation..."
python3 -c "import pytest; print('  • pytest installed')"

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "  ✓ Setup complete! You can now run:"
echo "    • python3 -m pytest -v         (run all tests)"
echo "    • python3 app.py               (run demo)"
echo "════════════════════════════════════════════════════════════════"

