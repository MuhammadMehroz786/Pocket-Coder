"""Main Telegram bot for PocketCoder."""
import asyncio
import os
import re
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from openai import OpenAI
from dotenv import load_dotenv

from config import Config
from logger import setup_logger
from claude_cli_wrapper import ClaudeCLIWrapper
from screenshot_utils import capture_project_screenshots
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent

# Load environment
load_dotenv()

logger = setup_logger(__name__)


class FileChangeHandler(FileSystemEventHandler):
    """Monitor file system changes in workspace."""
    
    def __init__(self):
        self.changes: list = []
        self.start_time = datetime.now()
    
    def on_created(self, event: FileSystemEvent):
        if not event.is_directory and self._is_recent(event):
            self.changes.append(f"📄 {Path(event.src_path).name}")
    
    def on_modified(self, event: FileSystemEvent):
        if not event.is_directory and self._is_recent(event):
            msg = f"✏️ {Path(event.src_path).name}"
            if msg not in self.changes:
                self.changes.append(msg)
    
    def _is_recent(self, event: FileSystemEvent) -> bool:
        try:
            file_path = Path(event.src_path)
            if file_path.exists():
                mod_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                return (datetime.now() - mod_time).seconds < 10
        except:
            pass
        return False


class UserSession:
    """Tracks a user's current project session."""
    
    def __init__(self):
        self.project_name: Optional[str] = None
        self.project_path: Optional[Path] = None
        self.claude_session: Optional[ClaudeCLIWrapper] = None
        self.file_handler: Optional[FileChangeHandler] = None
        self.file_observer: Optional[Observer] = None
        self.conversation_history: list = []
        # Pre-build conversation
        self.pending_project_idea: Optional[str] = None  # Idea waiting for confirmation
        self.project_requirements: list = []  # Gathered requirements
    
    def has_active_project(self) -> bool:
        return self.project_path is not None and self.project_path.exists()
    
    def has_pending_idea(self) -> bool:
        return self.pending_project_idea is not None


class TelegramClaudeBot:
    """Telegram bot with project sessions and OpenAI conversation."""
    
    def __init__(self):
        self.sessions: Dict[int, UserSession] = {}
        self.openai_client = None
        
        # Initialize OpenAI if key is available
        openai_key = os.getenv('OPENAI_API_KEY')
        if openai_key:
            self.openai_client = OpenAI(api_key=openai_key)
            logger.info("OpenAI initialized for conversation")
    
    def _get_session(self, user_id: int) -> UserSession:
        """Get or create user session."""
        if user_id not in self.sessions:
            self.sessions[user_id] = UserSession()
        return self.sessions[user_id]
    
    def _generate_project_name(self, message: str) -> str:
        """Generate a smart project folder name using OpenAI."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if self.openai_client:
            try:
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": 
                            "Generate a short, descriptive project folder name (2-3 words, lowercase, underscores). "
                            "Just return the name, nothing else. Example: student_gpa_dashboard"},
                        {"role": "user", "content": f"Project idea: {message[:200]}"}
                    ],
                    max_tokens=20
                )
                name = response.choices[0].message.content.strip().lower()
                name = re.sub(r'[^a-z0-9_]', '', name)[:30]
                if name:
                    return f"{name}_{timestamp}"
            except:
                pass
        
        # Fallback to simple extraction
        words = re.sub(r'[^a-zA-Z0-9\s]', '', message).split()[:3]
        name_part = '_'.join(words).lower()[:25] if words else 'project'
        return f"{name_part}_{timestamp}"
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        user_id = update.effective_user.id
        chat_id = update.effective_chat.id
        self._save_chat_id(chat_id)
        
        session = self._get_session(user_id)
        
        welcome = (
            "📱 *Welcome to PocketCoder!*\n\n"
            "I help you build apps and code right from your phone.\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "*💬 Just chat with me!*\n"
            "• Ask questions, I'll respond naturally\n"
            "• Say 'create...' or 'build...' to start a project\n"
            "• Keep talking to iterate on your project\n\n"
            "*⚡️ Commands:*\n"
            "/newproject - Start a fresh project\n"
            "/status - See current project info\n"
            "/clear - Clear conversation history\n\n"
        )
        
        if session.has_active_project():
            welcome += f"📁 *Current Project:* `{session.project_name}`\n"
        else:
            welcome += "📂 No active project. Just ask me to build something!\n"
        
        await update.message.reply_text(welcome, parse_mode='Markdown')
        logger.info(f"User {user_id} started, chat_id: {chat_id}")
    
    def _save_chat_id(self, chat_id: int):
        """Save chat ID to .env file."""
        env_file = Path(Config.DEFAULT_WORKSPACE) / ".env"
        if env_file.exists():
            content = env_file.read_text()
            if "TELEGRAM_CHAT_ID=" in content:
                lines = content.split('\n')
                new_lines = [f"TELEGRAM_CHAT_ID={chat_id}" if l.startswith("TELEGRAM_CHAT_ID=") else l for l in lines]
                env_file.write_text('\n'.join(new_lines))
            else:
                with open(env_file, 'a') as f:
                    f.write(f"\nTELEGRAM_CHAT_ID={chat_id}\n")
    
    async def newproject_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /newproject command."""
        user_id = update.effective_user.id
        session = self._get_session(user_id)
        
        # Close existing project
        if session.file_observer:
            session.file_observer.stop()
        
        # Reset session
        self.sessions[user_id] = UserSession()
        
        await update.message.reply_text(
            "🆕 *Starting fresh!*\n\n"
            "Your previous project is saved. Tell me what you want to build next!",
            parse_mode='Markdown'
        )
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command."""
        user_id = update.effective_user.id
        session = self._get_session(user_id)
        
        if session.has_active_project():
            # List files in project
            files = list(session.project_path.rglob('*'))
            file_list = '\n'.join([f"• {f.name}" for f in files[:10] if f.is_file()])
            
            msg = (
                f"📁 *Current Project:* `{session.project_name}`\n"
                f"📍 `{session.project_path}`\n\n"
                f"*Files:*\n{file_list or 'No files yet'}\n\n"
                f"💬 Keep chatting to modify this project,\n"
                f"or use /newproject to start fresh."
            )
        else:
            msg = "📂 No active project.\n\nTell me what you want to build!"
        
        await update.message.reply_text(msg, parse_mode='Markdown')
    
    async def clear_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /clear command."""
        user_id = update.effective_user.id
        session = self._get_session(user_id)
        session.conversation_history = []
        
        if session.claude_session:
            session.claude_session.clear_history()
        
        await update.message.reply_text("✅ Conversation cleared!", parse_mode='Markdown')
    
    async def show_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /show command - send screenshots of current project."""
        user_id = update.effective_user.id
        session = self._get_session(user_id)
        
        if not session.has_active_project():
            await update.message.reply_text("📂 No active project to show.\nCreate something first!")
            return
        
        await update.message.reply_text(f"📸 Capturing screenshots...\n📁 `{session.project_name}`", parse_mode='Markdown')
        
        try:
            screenshots = await capture_project_screenshots(session.project_path)
            if screenshots:
                for screenshot in screenshots:
                    await update.message.reply_photo(photo=open(screenshot, 'rb'))
                await update.message.reply_text(f"✅ {len(screenshots)} screenshot(s) sent!")
            else:
                await update.message.reply_text("No HTML files found in this project.")
        except Exception as e:
            logger.error(f"Screenshot failed: {e}")
            await update.message.reply_text(f"❌ Screenshot failed: {str(e)[:100]}")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle incoming messages."""
        user_id = update.effective_user.id
        message_text = update.message.text.strip()
        message_lower = message_text.lower()
        session = self._get_session(user_id)
        
        logger.info(f"User {user_id}: {message_text[:100]}")
        
        # Check for confirmation keywords if pending project
        if session.has_pending_idea():
            if any(kw in message_lower for kw in ['yes', 'go', 'start', 'build it', 'create it', 'do it', 'proceed', 'okay', 'ok', 'sure', 'yep', 'yeah']):
                # User confirmed - build the project
                full_prompt = session.pending_project_idea
                if session.project_requirements:
                    full_prompt += "\n\nAdditional requirements:\n" + "\n".join(session.project_requirements)
                session.pending_project_idea = None
                session.project_requirements = []
                await self._start_new_project(update, session, full_prompt)
                return
            elif any(kw in message_lower for kw in ['no', 'cancel', 'nevermind', 'stop', 'forget it']):
                session.pending_project_idea = None
                session.project_requirements = []
                await update.message.reply_text("👍 No problem! Let me know when you want to build something.")
                return
            else:
                # Add as additional requirement
                session.project_requirements.append(message_text)
                await self._continue_planning(update, session, message_text)
                return
        
        # Determine intent
        is_build = self._is_build_request(message_text)
        
        if is_build and not session.has_active_project():
            # Start planning conversation before building
            await self._start_planning(update, session, message_text)
        elif session.has_active_project():
            # Continue working on current project
            await self._continue_project(update, session, message_text)
        else:
            # Just conversation (no project yet)
            await self._handle_conversation(update, session, message_text)
    
    def _is_build_request(self, message: str) -> bool:
        """Check if message is a build/create request."""
        message_lower = message.lower()
        
        build_keywords = [
            'create', 'build', 'make', 'write', 'generate', 'develop',
            'code', 'script', 'app', 'application', 'website', 'page',
            'program', 'implement', 'add', 'modify', 'change', 'update',
            'fix', 'improve', 'enhance', 'refactor'
        ]
        
        # Short messages without build keywords = conversation
        if len(message.split()) <= 3:
            return any(kw in message_lower for kw in build_keywords[:8])
        
        return any(kw in message_lower for kw in build_keywords)
    
    async def _start_planning(self, update: Update, session: UserSession, message_text: str):
        """Start a planning conversation before building."""
        session.pending_project_idea = message_text
        session.project_requirements = []
        
        processing_msg = await update.message.reply_text("💭 ...")
        
        try:
            if self.openai_client:
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": 
                            "You're a helpful coding assistant. The user wants to build something. "
                            "Ask 1-2 quick clarifying questions about their project to understand it better. "
                            "Be friendly and concise. End with asking if they're ready to start building."},
                        {"role": "user", "content": f"I want to build: {message_text}"}
                    ],
                    max_tokens=200
                )
                reply = response.choices[0].message.content
            else:
                reply = (
                    f"Sounds like a great project! 🚀\n\n"
                    f"Before we start building, a quick question:\n"
                    f"• What's the main feature you want to focus on first?\n\n"
                    f"Or just say 'go' if you're ready to start!"
                )
            
            await processing_msg.delete()
            await update.message.reply_text(f"💡 {reply}")
            
        except Exception as e:
            await processing_msg.delete()
            # Fallback - just start building
            await self._start_new_project(update, session, message_text)
    
    async def _continue_planning(self, update: Update, session: UserSession, message_text: str):
        """Continue the planning conversation."""
        processing_msg = await update.message.reply_text("💭 ...")
        
        try:
            if self.openai_client:
                context = f"Original idea: {session.pending_project_idea}\n"
                if session.project_requirements:
                    context += f"Requirements discussed: {', '.join(session.project_requirements)}"
                
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": 
                            "You're helping plan a coding project. The user provided more details. "
                            "Acknowledge their input briefly. If you have enough info, suggest starting. "
                            "Otherwise ask ONE more clarifying question. Keep it short."},
                        {"role": "user", "content": f"{context}\n\nUser added: {message_text}"}
                    ],
                    max_tokens=150
                )
                reply = response.choices[0].message.content
            else:
                reply = "Got it! Anything else, or say 'go' to start building?"
            
            await processing_msg.delete()
            await update.message.reply_text(f"💬 {reply}")
            
        except Exception as e:
            await processing_msg.delete()
            await update.message.reply_text("Got it! Say 'go' when ready to build, or add more details.")
    
    async def _start_new_project(self, update: Update, session: UserSession, message_text: str):
        """Start a new project."""
        projects_dir = Path(Config.DEFAULT_WORKSPACE) / "Projects"
        projects_dir.mkdir(exist_ok=True)
        
        project_name = self._generate_project_name(message_text)
        project_path = projects_dir / project_name
        project_path.mkdir(exist_ok=True)
        
        session.project_name = project_name
        session.project_path = project_path
        
        processing_msg = await update.message.reply_text(
            f"🆕 *Creating new project...*\n📁 `{project_name}`",
            parse_mode='Markdown'
        )
        
        try:
            # Setup Claude session
            session.claude_session = ClaudeCLIWrapper(
                cli_command=Config.CLAUDE_CLI_COMMAND,
                workspace=str(project_path)
            )
            
            # Setup file monitoring
            session.file_handler = FileChangeHandler()
            session.file_observer = Observer()
            session.file_observer.schedule(session.file_handler, str(project_path), recursive=True)
            session.file_observer.start()
            
            session.file_handler.changes = []
            
            # Send to Claude
            response = session.claude_session.send_prompt(message_text)
            
            await asyncio.sleep(2)
            
            # Build response
            file_changes = session.file_handler.changes
            
            response_text = response[:2500] + "..." if len(response) > 2500 else response
            
            msg = f"✅ *Project Created!*\n📁 `{project_name}`\n\n{response_text}"
            
            if file_changes:
                msg += f"\n\n*Files:*\n" + '\n'.join(file_changes[:10])
            
            msg += "\n\n💡 _Keep chatting to modify this project!_"
            
            await processing_msg.delete()
            await update.message.reply_text(msg[:4000], parse_mode='Markdown')
            
            # Capture and send screenshots of HTML files
            try:
                screenshots = await capture_project_screenshots(session.project_path)
                if screenshots:
                    await update.message.reply_text("📸 *Preview:*", parse_mode='Markdown')
                    for screenshot in screenshots:
                        await update.message.reply_photo(photo=open(screenshot, 'rb'))
            except Exception as ss_err:
                logger.warning(f"Screenshot capture failed: {ss_err}")
            
        except Exception as e:
            await processing_msg.delete()
            await update.message.reply_text(f"❌ Error: {str(e)[:200]}")
    
    async def _continue_project(self, update: Update, session: UserSession, message_text: str):
        """Continue working on current project."""
        processing_msg = await update.message.reply_text(
            f"🔧 *Updating project...*\n📁 `{session.project_name}`",
            parse_mode='Markdown'
        )
        
        try:
            session.file_handler.changes = []
            
            # Send to Claude in project context
            response = session.claude_session.send_prompt(message_text)
            
            await asyncio.sleep(2)
            
            file_changes = session.file_handler.changes
            
            response_text = response[:2500] + "..." if len(response) > 2500 else response
            
            msg = f"✅ *Updated!*\n\n{response_text}"
            
            if file_changes:
                msg += f"\n\n*Changes:*\n" + '\n'.join(file_changes[:10])
            
            await processing_msg.delete()
            await update.message.reply_text(msg[:4000], parse_mode='Markdown')
            
            # Capture and send screenshots if HTML files changed
            try:
                html_changed = any('.html' in c.lower() for c in file_changes)
                if html_changed:
                    screenshots = await capture_project_screenshots(session.project_path)
                    if screenshots:
                        await update.message.reply_text("📸 *Updated Preview:*", parse_mode='Markdown')
                        for screenshot in screenshots:
                            await update.message.reply_photo(photo=open(screenshot, 'rb'))
            except Exception as ss_err:
                logger.warning(f"Screenshot capture failed: {ss_err}")
            
        except Exception as e:
            await processing_msg.delete()
            await update.message.reply_text(f"❌ Error: {str(e)[:200]}")
    
    async def _handle_conversation(self, update: Update, session: UserSession, message_text: str):
        """Handle conversational messages with OpenAI."""
        processing_msg = await update.message.reply_text("💬 ...")
        
        try:
            if self.openai_client:
                # Use OpenAI for natural conversation
                session.conversation_history.append({"role": "user", "content": message_text})
                
                # Keep last 10 messages for context
                history = session.conversation_history[-10:]
                
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": 
                            "You are a helpful coding assistant. Be friendly and conversational. "
                            "If the user wants to build something, encourage them to describe what they want. "
                            "Keep responses concise. You can help with code questions and planning."},
                        *history
                    ],
                    max_tokens=500
                )
                
                reply = response.choices[0].message.content
                session.conversation_history.append({"role": "assistant", "content": reply})
                
            else:
                # Fallback without OpenAI
                reply = (
                    "Hi! I'm ready to help you build something.\n\n"
                    "Just tell me what you want to create, like:\n"
                    "• 'Create a todo app'\n"
                    "• 'Build a calculator'\n"
                    "• 'Write a Python script that...'"
                )
            
            await processing_msg.delete()
            await update.message.reply_text(f"💬 {reply}")
            
        except Exception as e:
            await processing_msg.delete()
            await update.message.reply_text(f"❌ Error: {str(e)[:200]}")
    
    def run(self):
        """Start the bot."""
        try:
            Config.validate()
        except ValueError as e:
            logger.error(str(e))
            print(f"\n❌ {e}\n")
            return
        
        logger.info("Starting Telegram-Claude bot...")
        print("🤖 Starting Telegram-Claude bot...")
        
        application = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).build()
        
        application.add_handler(CommandHandler("start", self.start_command))
        application.add_handler(CommandHandler("newproject", self.newproject_command))
        application.add_handler(CommandHandler("status", self.status_command))
        application.add_handler(CommandHandler("clear", self.clear_command))
        application.add_handler(CommandHandler("show", self.show_command))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        print(f"✅ Bot started! Workspace: {Config.DEFAULT_WORKSPACE}")
        print("📱 Send messages to your bot on Telegram\n")
        application.run_polling(allowed_updates=Update.ALL_TYPES)


def main():
    bot = TelegramClaudeBot()
    bot.run()


if __name__ == '__main__':
    main()
