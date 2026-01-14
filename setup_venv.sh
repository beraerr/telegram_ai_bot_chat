#!/bin/bash

echo "🐍 Setting up Python Virtual Environment"
echo "=========================================="
echo ""

# Check Python version
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "Python version: $(python3 --version)"
echo ""

# Try to create venv, if it fails, provide instructions
if ! python3 -m venv venv 2>/dev/null; then
    echo "❌ Virtual environment creation failed."
    echo ""
    echo "You need to install python3-venv. Run:"
    echo "  sudo apt install python3-venv"
    echo ""
    echo "Or for Python 3.12 specifically:"
    echo "  sudo apt install python3.12-venv"
    echo ""
    exit 1
fi

# Remove old venv if exists
if [ -d "venv" ]; then
    echo "⚠️  Removing old virtual environment..."
    rm -rf venv
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi

echo "✅ Virtual environment created!"
echo ""

# Activate and upgrade pip
echo "⬆️  Upgrading pip..."
source venv/bin/activate
pip install --upgrade pip

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "=========================================="
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "Then run the bot:"
echo "  python bot.py"
echo ""
echo "Or use the run script:"
echo "  ./run_bot.sh"
echo ""
