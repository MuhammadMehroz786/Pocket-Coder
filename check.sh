#!/bin/bash
# Quick test to verify bot is ready to run

echo "🧪 Quick Bot Check"
echo "=================="
echo ""

# Check if in correct directory
if [ ! -f "telegram_claude_bot.py" ]; then
    echo "❌ Please run this from the bot directory"
    exit 1
fi

# Check virtual environment
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Run ./setup.sh first"
    exit 1
fi

# Activate venv
source venv/bin/activate

# Check dependencies
echo "Checking dependencies..."
python3 -c "import telegram" 2>/dev/null && echo "✅ python-telegram-bot" || echo "❌ python-telegram-bot missing"
python3 -c "from dotenv import load_dotenv" 2>/dev/null && echo "✅ python-dotenv" || echo "❌ python-dotenv missing"
python3 -c "from watchdog.observers import Observer" 2>/dev/null && echo "✅ watchdog" || echo "❌ watchdog missing"

echo ""

# Check .env
if [ -f ".env" ]; then
    if grep -q "your_bot_token_here" .env; then
        echo "⚠️  .env exists but bot token not configured"
        echo "   Edit .env and add your Telegram bot token"
    else
        echo "✅ .env configured"
    fi
else
    echo "❌ .env file missing. Run ./setup.sh"
fi

echo ""

# Check Claude CLI
if command -v claude &> /dev/null; then
    echo "✅ Claude CLI: $(claude --version)"
else
    echo "❌ Claude CLI not found"
fi

echo ""
echo "=================="

deactivate 2>/dev/null || true
