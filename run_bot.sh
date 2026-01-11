#!/bin/bash
# Startup script for Telegram-Claude bot

set -e

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "🤖 Starting Telegram-Claude Bot..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run install.sh first."
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please create it from .env.example"
    echo ""
    echo "Quick setup:"
    echo "  cp .env.example .env"
    echo "  nano .env  # Add your Telegram bot token"
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Run the bot
echo "🚀 Starting bot..."
echo ""
python telegram_claude_bot.py

# Deactivate on exit
deactivate
