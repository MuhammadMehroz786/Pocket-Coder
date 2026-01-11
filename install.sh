#!/bin/bash
# Installation script for Telegram-Claude bot

set -e

echo "🚀 Installing Telegram-Claude Bot..."
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Installation complete!"
echo ""
echo "📝 Next steps:"
echo ""
echo "1. Create a Telegram bot:"
echo "   • Open Telegram and search for @BotFather"
echo "   • Send /newbot and follow the instructions"
echo "   • Copy the bot token you receive"
echo ""
echo "2. Configure the bot:"
echo "   • Copy .env.example to .env:"
echo "     cp .env.example .env"
echo ""
echo "   • Edit .env and add your bot token:"
echo "     nano .env"
echo ""
echo "3. Run the bot:"
echo "   • Use the startup script:"
echo "     ./run_bot.sh"
echo ""
echo "   • Or manually:"
echo "     source venv/bin/activate"
echo "     python telegram_claude_bot.py"
echo ""
