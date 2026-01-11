# Quick Reference

## Setup Commands

```bash
# First-time setup (recommended)
./setup.sh

# Or manual installation
./install.sh
cp .env.example .env
nano .env  # Add your bot token
```

## Running the Bot

```bash
# Start the bot
./run_bot.sh

# Check if everything is configured
./check.sh
```

## Telegram Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Show welcome message and help |
| `/status` | Check bot status and session info |
| `/workspace` | List files in workspace |
| `/clear` | Clear conversation history |

## Example Prompts

### Simple Scripts
```
Create a Python script that calculates prime numbers
```

### Web Development
```
Build a landing page with HTML, CSS, and a contact form
```

### Data Processing
```
Make a CSV parser that extracts emails from a file
```

### Full Apps
```
Create a todo app with:
- HTML/CSS frontend
- JavaScript for interactivity
- Local storage for persistence
```

## Troubleshooting

### Bot doesn't respond
1. Check logs: `tail -f telegram_claude_bot.log`
2. Verify bot is running: `ps aux | grep telegram_claude_bot`
3. Restart: Stop with Ctrl+C, then `./run_bot.sh`

### Claude CLI errors
1. Test CLI: `claude --version`
2. Try manual command: `claude --print "test"`
3. Check workspace permissions

### Import errors
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## File Locations

- **Workspace**: `/Users/apple/Desktop/Call to Make`
- **Logs**: `telegram_claude_bot.log`
- **Config**: `.env`
- **Virtual env**: `venv/`
