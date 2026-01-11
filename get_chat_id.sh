#!/bin/bash
# Get your Telegram Chat ID
# Run this after messaging your bot at least once

source "$(dirname "$0")/venv/bin/activate"

BOT_TOKEN=$(grep TELEGRAM_BOT_TOKEN "$(dirname "$0")/.env" | cut -d'=' -f2)

if [ -z "$BOT_TOKEN" ] || [ "$BOT_TOKEN" = "your_bot_token_here" ]; then
    echo "❌ Please configure your Telegram bot token in .env first"
    exit 1
fi

echo "🔍 Fetching your Chat ID..."
echo ""

RESPONSE=$(curl -s "https://api.telegram.org/bot$BOT_TOKEN/getUpdates")

# Extract chat ID using Python
CHAT_ID=$(python3 -c "
import json
import sys
data = json.loads('''$RESPONSE''')
if data.get('result'):
    for msg in data['result']:
        if 'message' in msg:
            print(msg['message']['chat']['id'])
            break
")

if [ -z "$CHAT_ID" ]; then
    echo "❌ No messages found. Please:"
    echo "   1. Open Telegram"
    echo "   2. Search for your bot"
    echo "   3. Send any message to it"
    echo "   4. Run this script again"
else
    echo "✅ Your Chat ID: $CHAT_ID"
    echo ""
    echo "Add this to your .env file:"
    echo "TELEGRAM_CHAT_ID=$CHAT_ID"
    echo ""
    
    # Ask to add automatically
    read -p "Add to .env automatically? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        if grep -q "TELEGRAM_CHAT_ID" "$(dirname "$0")/.env"; then
            sed -i.bak "s/TELEGRAM_CHAT_ID=.*/TELEGRAM_CHAT_ID=$CHAT_ID/" "$(dirname "$0")/.env"
        else
            echo "TELEGRAM_CHAT_ID=$CHAT_ID" >> "$(dirname "$0")/.env"
        fi
        echo "✅ Added to .env!"
    fi
fi
