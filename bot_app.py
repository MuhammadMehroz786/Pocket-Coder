"""
Telegram-Claude Bot Desktop Application
A macOS menu bar app for controlling the Telegram-Claude bot
"""
import rumps
import subprocess
import threading
import os
import sys
from pathlib import Path
from datetime import datetime

# Get the directory where this script is located
APP_DIR = Path(__file__).parent.absolute()


def show_message(title, message):
    """Show a message to the user (using alert for reliability)"""
    rumps.alert(title=title, message=message)


class TelegramClaudeBotApp(rumps.App):
    """macOS Menu Bar Application for Telegram-Claude Bot"""
    
    def __init__(self):
        super(TelegramClaudeBotApp, self).__init__(
            "🤖",
            title="🤖",
            quit_button=None
        )
        
        self.bot_process = None
        self.is_running = False
        self.log_lines = []
        
        # Store reference to status item
        self.status_item = rumps.MenuItem("Status: ⏹️ Stopped", callback=None)
        
        # Build menu
        self.menu = [
            self.status_item,
            None,  # Separator
            rumps.MenuItem("▶️ Start Bot", callback=self.start_bot),
            rumps.MenuItem("⏹️ Stop Bot", callback=self.stop_bot),
            None,  # Separator
            rumps.MenuItem("📁 Open Workspace", callback=self.open_workspace),
            rumps.MenuItem("📋 View Logs", callback=self.view_logs),
            rumps.MenuItem("⚙️ Edit Config", callback=self.edit_config),
            None,  # Separator
            rumps.MenuItem("🔧 Run Setup", callback=self.run_setup),
            rumps.MenuItem("🏥 Health Check", callback=self.run_check),
            None,  # Separator
            rumps.MenuItem("📖 Quick Reference", callback=self.open_reference),
            rumps.MenuItem("❓ Help", callback=self.show_help),
            None,  # Separator
            rumps.MenuItem("Quit", callback=self.quit_app)
        ]
    
    def update_status(self):
        """Update the status menu item"""
        if self.is_running:
            self.status_item.title = "Status: ✅ Running"
            self.title = "🤖✅"
        else:
            self.status_item.title = "Status: ⏹️ Stopped"
            self.title = "🤖"
    
    @rumps.clicked("▶️ Start Bot")
    def start_bot(self, _):
        """Start the Telegram bot"""
        if self.is_running:
            show_message("Already Running", "The bot is already running!")
            return
        
        # Check if .env exists
        env_file = APP_DIR / ".env"
        if not env_file.exists():
            show_message("Configuration Missing", "Please run Setup first to configure the bot.")
            return
        
        # Check if token is configured
        with open(env_file) as f:
            if "your_bot_token_here" in f.read():
                show_message("Token Not Set", "Please configure your Telegram bot token.\n\nClick 'Edit Config' to add your token.")
                return
        
        try:
            # Start the bot in a subprocess
            venv_python = APP_DIR / "venv" / "bin" / "python"
            bot_script = APP_DIR / "telegram_claude_bot.py"
            
            if not venv_python.exists():
                show_message("Setup Required", "Virtual environment not found. Please run Setup first.")
                return
            
            self.bot_process = subprocess.Popen(
                [str(venv_python), str(bot_script)],
                cwd=str(APP_DIR),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            
            self.is_running = True
            self.update_status()
            
            # Start log monitoring thread
            threading.Thread(target=self.monitor_logs, daemon=True).start()
            
            show_message("Bot Started! ✅", "The bot is now running.\n\nOpen Telegram and message your bot!")
            
        except Exception as e:
            show_message("Error", f"Failed to start bot:\n\n{str(e)[:100]}")
    
    def monitor_logs(self):
        """Monitor bot output in background"""
        if self.bot_process:
            for line in self.bot_process.stdout:
                self.log_lines.append(f"{datetime.now().strftime('%H:%M:%S')} {line.strip()}")
                # Keep only last 100 lines
                if len(self.log_lines) > 100:
                    self.log_lines.pop(0)
            
            # Process ended
            self.is_running = False
            self.update_status()
    
    @rumps.clicked("⏹️ Stop Bot")
    def stop_bot(self, _):
        """Stop the Telegram bot"""
        if not self.is_running or not self.bot_process:
            show_message("Not Running", "The bot is not currently running.")
            return
        
        try:
            self.bot_process.terminate()
            self.bot_process.wait(timeout=5)
        except:
            self.bot_process.kill()
        
        self.is_running = False
        self.bot_process = None
        self.update_status()
        
        show_message("Bot Stopped ⏹️", "The bot has been stopped.")
    
    @rumps.clicked("📁 Open Workspace")
    def open_workspace(self, _):
        """Open workspace folder in Finder"""
        subprocess.run(["open", str(APP_DIR)])
    
    @rumps.clicked("📋 View Logs")
    def view_logs(self, _):
        """View recent logs"""
        log_file = APP_DIR / "telegram_claude_bot.log"
        if log_file.exists():
            subprocess.run(["open", "-a", "Console", str(log_file)])
        else:
            # Show recent in-memory logs
            if self.log_lines:
                log_text = "\n".join(self.log_lines[-20:])
                rumps.alert(title="Recent Logs", message=log_text or "No logs yet")
            else:
                rumps.alert(title="Logs", message="No logs available. Start the bot first.")
    
    @rumps.clicked("⚙️ Edit Config")
    def edit_config(self, _):
        """Open .env file for editing"""
        env_file = APP_DIR / ".env"
        if not env_file.exists():
            # Create from example
            example = APP_DIR / ".env.example"
            if example.exists():
                import shutil
                shutil.copy(example, env_file)
        
        subprocess.run(["open", "-a", "TextEdit", str(env_file)])
    
    @rumps.clicked("🔧 Run Setup")
    def run_setup(self, _):
        """Run the setup script"""
        subprocess.run([
            "osascript", "-e",
            f'tell app "Terminal" to do script "cd \\"{APP_DIR}\\" && ./setup.sh"'
        ])
    
    @rumps.clicked("🏥 Health Check")
    def run_check(self, _):
        """Run health check"""
        try:
            result = subprocess.run(
                ["./check.sh"],
                cwd=str(APP_DIR),
                capture_output=True,
                text=True,
                timeout=10
            )
            rumps.alert(title="Health Check Results", message=result.stdout or result.stderr or "Check complete")
        except Exception as e:
            rumps.alert(title="Health Check", message=f"Error running check: {str(e)}")
    
    @rumps.clicked("📖 Quick Reference")
    def open_reference(self, _):
        """Open quick reference guide"""
        ref_file = APP_DIR / "QUICK_REFERENCE.md"
        if ref_file.exists():
            subprocess.run(["open", str(ref_file)])
        else:
            subprocess.run(["open", str(APP_DIR / "README.md")])
    
    @rumps.clicked("❓ Help")
    def show_help(self, _):
        """Show help information"""
        help_text = """
Telegram-Claude Bot

Control your bot from this menu:

• ▶️ Start Bot - Launch the Telegram bot
• ⏹️ Stop Bot - Stop the running bot
• 📁 Workspace - Open files folder
• 📋 Logs - View activity logs
• ⚙️ Config - Edit bot settings
• 🔧 Setup - First-time configuration
• 🏥 Health Check - Verify setup

Need your bot token? Message @BotFather on Telegram.
        """
        rumps.alert(title="Help - Telegram Claude Bot", message=help_text.strip())
    
    @rumps.clicked("Quit")
    def quit_app(self, _):
        """Quit the application"""
        if self.is_running:
            self.stop_bot(None)
        rumps.quit_application()


def main():
    """Main entry point"""
    TelegramClaudeBotApp().run()


if __name__ == "__main__":
    main()
