"""
PocketCoder - Full Desktop Application
A macOS desktop app for controlling the Telegram-Claude bot
Uses PyQt6 for the GUI
"""
import sys
import os
import subprocess
import threading
from pathlib import Path
from datetime import datetime

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QLineEdit, QTabWidget,
    QGroupBox, QMessageBox, QFileDialog, QStatusBar, QFrame
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt6.QtGui import QFont

# Get the directory where this script is located
APP_DIR = Path(__file__).parent.absolute()
PROJECTS_DIR = APP_DIR / "Projects"


class LogSignals(QObject):
    """Signals for thread-safe log updates"""
    log_message = pyqtSignal(str)


class CallToMakeApp(QMainWindow):
    """Full Desktop Application for PocketCoder"""
    
    def __init__(self):
        super().__init__()
        self.bot_process = None
        self.is_running = False
        self.log_signals = LogSignals()
        self.log_signals.log_message.connect(self.add_log)
        
        # Create projects directory
        PROJECTS_DIR.mkdir(exist_ok=True)
        
        self.init_ui()
        self.load_config()
        self.check_status()
        
        # Status check timer
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.check_status)
        self.status_timer.start(5000)  # Check every 5 seconds
    
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("📱 PocketCoder")
        self.setMinimumSize(750, 600)
        self.resize(800, 650)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QHBoxLayout()
        title = QLabel("📱 PocketCoder")
        title.setFont(QFont("Helvetica", 28, QFont.Weight.Bold))
        header.addWidget(title)
        
        header.addStretch()
        
        self.status_label = QLabel("⏹️ Stopped")
        self.status_label.setFont(QFont("Helvetica", 16))
        header.addWidget(self.status_label)
        
        layout.addLayout(header)
        
        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(line)
        
        # Tab widget
        tabs = QTabWidget()
        tabs.setFont(QFont("Helvetica", 13))
        layout.addWidget(tabs)
        
        # Create tabs
        tabs.addTab(self.create_control_tab(), "📱 Control")
        tabs.addTab(self.create_settings_tab(), "⚙️ Settings")
        tabs.addTab(self.create_logs_tab(), "📋 Logs")
        tabs.addTab(self.create_help_tab(), "❓ Help")
        
        # Status bar
        self.statusBar().showMessage(f"Workspace: {APP_DIR}")
    
    def create_control_tab(self):
        """Create the main control panel"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Big buttons
        btn_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("▶️  Start Bot")
        self.start_btn.setFont(QFont("Helvetica", 16, QFont.Weight.Bold))
        self.start_btn.setMinimumHeight(60)
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border-radius: 10px;
                padding: 15px;
            }
            QPushButton:hover { background-color: #45a049; }
            QPushButton:disabled { background-color: #cccccc; }
        """)
        self.start_btn.clicked.connect(self.start_bot)
        btn_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("⏹️  Stop Bot")
        self.stop_btn.setFont(QFont("Helvetica", 16, QFont.Weight.Bold))
        self.stop_btn.setMinimumHeight(60)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border-radius: 10px;
                padding: 15px;
            }
            QPushButton:hover { background-color: #da190b; }
            QPushButton:disabled { background-color: #cccccc; }
        """)
        self.stop_btn.clicked.connect(self.stop_bot)
        self.stop_btn.setEnabled(False)
        btn_layout.addWidget(self.stop_btn)
        
        layout.addLayout(btn_layout)
        
        # Info group
        info_group = QGroupBox("Bot Information")
        info_layout = QVBoxLayout(info_group)
        
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        self.info_text.setMaximumHeight(120)
        self.info_text.setFont(QFont("Menlo", 12))
        info_layout.addWidget(self.info_text)
        
        layout.addWidget(info_group)
        
        # Projects group
        projects_group = QGroupBox("📁 Projects Folder")
        projects_layout = QVBoxLayout(projects_group)
        
        projects_info = QLabel(f"New projects created at: {PROJECTS_DIR}")
        projects_info.setWordWrap(True)
        projects_layout.addWidget(projects_info)
        
        proj_btn_layout = QHBoxLayout()
        open_proj_btn = QPushButton("📂 Open Projects Folder")
        open_proj_btn.clicked.connect(lambda: subprocess.run(['open', str(PROJECTS_DIR)]))
        proj_btn_layout.addWidget(open_proj_btn)
        
        open_ws_btn = QPushButton("📁 Open Workspace")
        open_ws_btn.clicked.connect(lambda: subprocess.run(['open', str(APP_DIR)]))
        proj_btn_layout.addWidget(open_ws_btn)
        projects_layout.addLayout(proj_btn_layout)
        
        layout.addWidget(projects_group)
        
        # Quick actions
        actions_group = QGroupBox("Quick Actions")
        actions_layout = QHBoxLayout(actions_group)
        
        log_btn = QPushButton("📋 View Logs")
        log_btn.clicked.connect(self.view_logs)
        actions_layout.addWidget(log_btn)
        
        refresh_btn = QPushButton("🔄 Refresh Status")
        refresh_btn.clicked.connect(self.check_status)
        actions_layout.addWidget(refresh_btn)
        
        layout.addWidget(actions_group)
        
        layout.addStretch()
        return widget
    
    def create_settings_tab(self):
        """Create settings panel"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Token group
        token_group = QGroupBox("Telegram Bot Token")
        token_layout = QHBoxLayout(token_group)
        
        self.token_input = QLineEdit()
        self.token_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.token_input.setPlaceholderText("Paste your bot token here...")
        token_layout.addWidget(self.token_input)
        
        show_btn = QPushButton("👁️")
        show_btn.setMaximumWidth(40)
        show_btn.clicked.connect(self.toggle_token)
        token_layout.addWidget(show_btn)
        
        save_btn = QPushButton("💾 Save")
        save_btn.clicked.connect(self.save_token)
        token_layout.addWidget(save_btn)
        
        layout.addWidget(token_group)
        
        # Chat ID group
        chatid_group = QGroupBox("Telegram Chat ID")
        chatid_layout = QHBoxLayout(chatid_group)
        
        self.chatid_input = QLineEdit()
        self.chatid_input.setReadOnly(True)
        self.chatid_input.setPlaceholderText("Auto-filled when you message your bot")
        chatid_layout.addWidget(self.chatid_input)
        
        layout.addWidget(chatid_group)
        
        # Projects folder
        folder_group = QGroupBox("Projects Folder")
        folder_layout = QHBoxLayout(folder_group)
        
        self.folder_input = QLineEdit(str(PROJECTS_DIR))
        self.folder_input.setReadOnly(True)
        folder_layout.addWidget(self.folder_input)
        
        choose_btn = QPushButton("📂 Choose...")
        choose_btn.clicked.connect(self.choose_folder)
        folder_layout.addWidget(choose_btn)
        
        layout.addWidget(folder_group)
        
        # Edit .env button
        env_group = QGroupBox("Advanced Settings")
        env_layout = QVBoxLayout(env_group)
        
        env_btn = QPushButton("📝 Edit .env File")
        env_btn.clicked.connect(self.edit_env)
        env_layout.addWidget(env_btn)
        
        env_label = QLabel("Edit .env for phone calling and other advanced settings")
        env_label.setStyleSheet("color: gray;")
        env_layout.addWidget(env_label)
        
        layout.addWidget(env_group)
        
        layout.addStretch()
        return widget
    
    def create_logs_tab(self):
        """Create logs panel"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Menlo", 11))
        self.log_text.setStyleSheet("background-color: #1e1e1e; color: #d4d4d4;")
        layout.addWidget(self.log_text)
        
        btn_layout = QHBoxLayout()
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh_logs)
        btn_layout.addWidget(refresh_btn)
        
        clear_btn = QPushButton("🗑️ Clear")
        clear_btn.clicked.connect(lambda: self.log_text.clear())
        btn_layout.addWidget(clear_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        return widget
    
    def create_help_tab(self):
        """Create help panel"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        help_text = QTextEdit()
        help_text.setReadOnly(True)
        help_text.setFont(QFont("Helvetica", 13))
        help_text.setHtml("""
        <h2>🤖 PocketCoder - Help</h2>
        
        <h3>Getting Started</h3>
        <ol>
            <li><b>Get a Telegram Bot Token:</b>
                <ul>
                    <li>Open Telegram, search for @BotFather</li>
                    <li>Send /newbot and follow prompts</li>
                    <li>Copy the token</li>
                </ul>
            </li>
            <li><b>Configure:</b> Paste token in Settings tab</li>
            <li><b>Start:</b> Click "Start Bot" in Control tab</li>
            <li><b>Use:</b> Message your bot on Telegram!</li>
        </ol>
        
        <h3>Telegram Commands</h3>
        <table>
            <tr><td><code>/start</code></td><td>Register and show help</td></tr>
            <tr><td><code>/status</code></td><td>Check bot status</td></tr>
            <tr><td><code>/workspace</code></td><td>List files</td></tr>
            <tr><td><code>/clear</code></td><td>Clear conversation</td></tr>
        </table>
        
        <h3>Example Requests</h3>
        <ul>
            <li>"Create a Python calculator app"</li>
            <li>"Build an HTML portfolio page"</li>
            <li>"Make a todo list with JavaScript"</li>
        </ul>
        
        <h3>Project Folders</h3>
        <p>Each project is created in its own folder inside:<br>
        <code>Projects/</code></p>
        """)
        layout.addWidget(help_text)
        
        return widget
    
    def load_config(self):
        """Load configuration"""
        env_file = APP_DIR / ".env"
        if env_file.exists():
            content = env_file.read_text()
            for line in content.split('\n'):
                if line.startswith('TELEGRAM_BOT_TOKEN='):
                    token = line.split('=', 1)[1].strip()
                    if token != 'your_bot_token_here':
                        self.token_input.setText(token)
                elif line.startswith('TELEGRAM_CHAT_ID='):
                    self.chatid_input.setText(line.split('=', 1)[1].strip())
        self.update_info()
    
    def save_token(self):
        """Save token to .env"""
        token = self.token_input.text().strip()
        if not token:
            QMessageBox.warning(self, "Error", "Please enter a token")
            return
        
        env_file = APP_DIR / ".env"
        if not env_file.exists():
            import shutil
            shutil.copy(APP_DIR / ".env.example", env_file)
        
        content = env_file.read_text()
        if 'TELEGRAM_BOT_TOKEN=' in content:
            lines = [f'TELEGRAM_BOT_TOKEN={token}' if l.startswith('TELEGRAM_BOT_TOKEN=') else l for l in content.split('\n')]
            env_file.write_text('\n'.join(lines))
        else:
            with open(env_file, 'a') as f:
                f.write(f'\nTELEGRAM_BOT_TOKEN={token}\n')
        
        QMessageBox.information(self, "Saved", "Token saved!")
        self.update_info()
    
    def toggle_token(self):
        """Toggle token visibility"""
        if self.token_input.echoMode() == QLineEdit.EchoMode.Password:
            self.token_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.token_input.setEchoMode(QLineEdit.EchoMode.Password)
    
    def choose_folder(self):
        """Choose projects folder"""
        folder = QFileDialog.getExistingDirectory(self, "Choose Projects Folder", str(PROJECTS_DIR))
        if folder:
            self.folder_input.setText(folder)
    
    def start_bot(self):
        """Start the bot"""
        if self.is_running:
            return
        
        token = self.token_input.text()
        if not token or token == 'your_bot_token_here':
            QMessageBox.warning(self, "Error", "Please configure your Telegram bot token first!")
            return
        
        try:
            subprocess.run(['pkill', '-f', 'telegram_claude_bot.py'], capture_output=True)
            
            venv_python = APP_DIR / "venv" / "bin" / "python"
            bot_script = APP_DIR / "telegram_claude_bot.py"
            
            self.bot_process = subprocess.Popen(
                [str(venv_python), str(bot_script)],
                cwd=str(APP_DIR),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            
            self.is_running = True
            self.update_status()
            self.add_log("✅ Bot started!")
            
            threading.Thread(target=self.monitor_output, daemon=True).start()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to start: {e}")
    
    def stop_bot(self):
        """Stop the bot"""
        if self.bot_process:
            self.bot_process.terminate()
        subprocess.run(['pkill', '-f', 'telegram_claude_bot.py'], capture_output=True)
        
        self.is_running = False
        self.bot_process = None
        self.update_status()
        self.add_log("⏹️ Bot stopped")
    
    def monitor_output(self):
        """Monitor bot output"""
        if self.bot_process:
            for line in self.bot_process.stdout:
                self.log_signals.log_message.emit(line.strip())
            self.is_running = False
    
    def add_log(self, message):
        """Add log message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
    
    def update_status(self):
        """Update status display"""
        if self.is_running:
            self.status_label.setText("✅ Running")
            self.status_label.setStyleSheet("color: green;")
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
        else:
            self.status_label.setText("⏹️ Stopped")
            self.status_label.setStyleSheet("color: gray;")
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
    
    def update_info(self):
        """Update info display"""
        token = self.token_input.text()
        token_status = "✅ Configured" if token and token != 'your_bot_token_here' else "❌ Not set"
        chatid = self.chatid_input.text()
        chatid_status = f"✅ {chatid}" if chatid else "❌ Send /start to bot"
        
        self.info_text.setText(f"""
Token: {token_status}
Chat ID: {chatid_status}
Projects: {PROJECTS_DIR}
Claude CLI: claude --dangerously-skip-permissions
        """.strip())
    
    def check_status(self):
        """Check if bot is running"""
        result = subprocess.run(['pgrep', '-f', 'telegram_claude_bot.py'], capture_output=True)
        self.is_running = result.returncode == 0
        self.update_status()
    
    def view_logs(self):
        """Open log file"""
        log_file = APP_DIR / "telegram_claude_bot.log"
        if log_file.exists():
            subprocess.run(['open', str(log_file)])
    
    def refresh_logs(self):
        """Refresh logs"""
        log_file = APP_DIR / "telegram_claude_bot.log"
        bot_output = APP_DIR / "bot_output.log"
        
        content = ""
        if log_file.exists():
            content = log_file.read_text()[-10000:]
        if bot_output.exists():
            content += "\n\n--- Bot Output ---\n" + bot_output.read_text()[-5000:]
        
        self.log_text.setText(content)
    
    def edit_env(self):
        """Edit .env file"""
        env_file = APP_DIR / ".env"
        if not env_file.exists():
            import shutil
            shutil.copy(APP_DIR / ".env.example", env_file)
        subprocess.run(['open', '-a', 'TextEdit', str(env_file)])


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = CallToMakeApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
