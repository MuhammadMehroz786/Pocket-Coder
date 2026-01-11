"""Quick test to verify bot setup is correct."""
import sys
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported."""
    try:
        import telegram
        print("✅ python-telegram-bot installed")
    except ImportError:
        print("❌ python-telegram-bot NOT installed")
        return False
    
    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv installed")
    except ImportError:
        print("❌ python-dotenv NOT installed")
        return False
    
    try:
        from watchdog.observers import Observer
        print("✅ watchdog installed")
    except ImportError:
        print("❌ watchdog NOT installed")
        return False
    
    try:
        import rumps
        print("✅ rumps installed (desktop app)")
    except ImportError:
        print("⚠️  rumps NOT installed (desktop app won't work)")
    
    return True

def test_files():
    """Test that all required files exist."""
    required_files = [
        'telegram_claude_bot.py',
        'claude_cli_wrapper.py',
        'config.py',
        'logger.py',
        'requirements.txt',
        '.env.example',
        'install.sh',
        'run_bot.sh',
        'README.md'
    ]
    
    all_exist = True
    for file in required_files:
        if Path(file).exists():
            print(f"✅ {file} exists")
        else:
            print(f"❌ {file} NOT found")
            all_exist = False
    
    return all_exist

def test_env():
    """Test environment configuration."""
    if not Path('.env').exists():
        print("⚠️  .env file not found (you need to create it)")
        print("   Run: cp .env.example .env")
        return False
    
    from dotenv import load_dotenv
    import os
    
    load_dotenv()
    
    if os.getenv('TELEGRAM_BOT_TOKEN'):
        if os.getenv('TELEGRAM_BOT_TOKEN') == 'your_bot_token_here':
            print("⚠️  TELEGRAM_BOT_TOKEN is still the default value")
            print("   Please update .env with your actual bot token")
            return False
        else:
            print("✅ TELEGRAM_BOT_TOKEN is configured")
            return True
    else:
        print("❌ TELEGRAM_BOT_TOKEN not set in .env")
        return False

def main():
    """Run all tests."""
    print("🧪 Testing Telegram-Claude Bot Setup\n")
    print("=" * 50)
    print("\n1. Testing Python Dependencies:")
    print("-" * 50)
    imports_ok = test_imports()
    
    print("\n2. Testing File Structure:")
    print("-" * 50)
    files_ok = test_files()
    
    print("\n3. Testing Environment Configuration:")
    print("-" * 50)
    env_ok = test_env()
    
    print("\n" + "=" * 50)
    if imports_ok and files_ok:
        print("\n✅ Setup is complete!")
        if not env_ok:
            print("\n📝 Next step: Configure your .env file")
            print("   1. Copy: cp .env.example .env")
            print("   2. Edit: nano .env")
            print("   3. Add your Telegram bot token")
        else:
            print("\n🚀 You're ready to run the bot!")
            print("   ./run_bot.sh")
    else:
        print("\n❌ Setup incomplete. Please run: ./install.sh")
        sys.exit(1)

if __name__ == '__main__':
    main()
