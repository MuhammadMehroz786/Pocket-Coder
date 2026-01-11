"""Configuration management for Telegram-Claude bot."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Bot configuration settings."""
    
    # Telegram settings
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    
    # Workspace settings
    DEFAULT_WORKSPACE = os.getenv(
        'DEFAULT_WORKSPACE',
        str(Path.home() / 'Desktop' / 'Call to Make')
    )
    
    # Claude CLI settings
    CLAUDE_CLI_COMMAND = os.getenv('CLAUDE_CLI_COMMAND', 'claude')
    
    # Logging settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = 'telegram_claude_bot.log'
    
    # Safety settings
    REQUIRE_CONFIRMATION_FOR_DELETE = True
    REQUIRE_CONFIRMATION_FOR_OVERWRITE = True
    
    # Session settings
    SESSION_TIMEOUT = 3600  # 1 hour in seconds
    MAX_CONVERSATION_HISTORY = 20  # messages
    
    @classmethod
    def validate(cls):
        """Validate required configuration."""
        if not cls.TELEGRAM_BOT_TOKEN:
            raise ValueError(
                "TELEGRAM_BOT_TOKEN not found. "
                "Please set it in .env file or environment variables."
            )
        
        # Ensure workspace exists
        workspace_path = Path(cls.DEFAULT_WORKSPACE)
        if not workspace_path.exists():
            workspace_path.mkdir(parents=True, exist_ok=True)
            print(f"Created workspace directory: {workspace_path}")
        
        return True
