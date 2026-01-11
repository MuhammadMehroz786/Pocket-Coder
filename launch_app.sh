#!/bin/bash
# Launch the Telegram-Claude Bot as a menu bar app

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check virtual environment
if [ ! -d "venv" ]; then
    echo "❌ Please run ./setup.sh first to install dependencies"
    exit 1
fi

# Activate and run
source venv/bin/activate
python bot_app.py
