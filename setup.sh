#!/bin/bash
# Complete setup for Call to Make - Telegram + Phone Notification System

set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📞 Call to Make - Complete Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Step 1: Check requirements
echo "📋 Step 1/6: Checking requirements..."
command -v python3 >/dev/null 2>&1 || { echo "❌ Python 3 required"; exit 1; }
echo "✅ Python: $(python3 --version)"

command -v claude >/dev/null 2>&1 || { echo "❌ Claude CLI required"; exit 1; }
echo "✅ Claude CLI: $(claude --version)"
echo ""

# Step 2: Setup virtual environment
echo "📋 Step 2/6: Setting up Python environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "   Created virtual environment"
fi
source venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo "✅ Python environment ready"
echo ""

# Step 3: Configure .env
echo "📋 Step 3/6: Configuring settings..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "   Created .env from template"
fi

# Check Telegram token
if grep -q "your_bot_token_here" .env; then
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "🔑 TELEGRAM BOT TOKEN REQUIRED"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Create a Telegram bot:"
    echo "  1. Open Telegram, search for @BotFather"
    echo "  2. Send /newbot"
    echo "  3. Follow the prompts"
    echo "  4. Copy the token"
    echo ""
    read -p "Enter your Telegram bot token: " bot_token
    
    if [ -n "$bot_token" ]; then
        sed -i.bak "s/your_bot_token_here/$bot_token/" .env
        rm .env.bak 2>/dev/null || true
        echo "✅ Token saved"
    else
        echo "⚠️  Skipped - you'll need to edit .env manually"
    fi
fi
echo ""

# Step 4: Test configuration
echo "📋 Step 4/6: Testing configuration..."
python3 test_setup.py 2>/dev/null || echo "   Some tests may have failed"
echo ""

# Step 5: Update desktop app
echo "📋 Step 5/6: Installing desktop app..."
if [ -d "Telegram Claude Bot.app" ]; then
    cp -r "Telegram Claude Bot.app" /Applications/
    echo "✅ App installed to /Applications"
fi
echo ""

# Step 6: Final instructions
echo "📋 Step 6/6: Setup complete!"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🎉 CALL TO MAKE - READY!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📱 TELEGRAM NOTIFICATIONS:"
echo "   1. Launch 'Telegram Claude Bot' from Applications"
echo "   2. Click 🤖 in menu bar → Start Bot"
echo "   3. Message your bot on Telegram"
echo "   4. Send /start to save your Chat ID"
echo ""
echo "📞 PHONE CALLS (Optional):"
echo "   If you want Claude to call you, add to .env:"
echo "   - CALLME_PHONE_PROVIDER (telnyx or twilio)"
echo "   - CALLME_PHONE_ACCOUNT_SID"
echo "   - CALLME_PHONE_AUTH_TOKEN"
echo "   - CALLME_PHONE_NUMBER"
echo "   - CALLME_USER_PHONE_NUMBER"
echo "   - CALLME_OPENAI_API_KEY"
echo "   - CALLME_NGROK_AUTHTOKEN"
echo ""
echo "🤖 CLAUDE CODE INTEGRATION:"
echo "   Add to ~/.claude/settings.json:"
echo '   {"env": {"TELEGRAM_BOT_TOKEN": "your_token", "TELEGRAM_CHAT_ID": "your_id"}}'
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
