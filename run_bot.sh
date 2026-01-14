#!/bin/bash

echo "🤖 Starting Telegram Bot"
echo "======================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "Please make sure your bot token is in the .env file"
    exit 1
fi

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo ""
    echo "Please run setup first:"
    echo "  ./setup_venv.sh"
    echo ""
    exit 1
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import telegram" 2>/dev/null; then
    echo "❌ Dependencies not installed!"
    echo ""
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo ""
fi

echo "✅ Everything is ready!"
echo ""
echo "🚀 Starting bot..."
echo "Press Ctrl+C to stop the bot"
echo ""
echo "======================="
echo ""

# Run the bot
python bot.py
