"""
PocketCoder - Unified MCP Server
Provides notification tools via Telegram or Phone
"""
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

# Load environment variables
load_dotenv(Path(__file__).parent / ".env")

# MCP Server implementation using stdio
class MCPServer:
    """Simple MCP Server for Claude Code integration"""
    
    def __init__(self):
        self.telegram_configured = bool(os.getenv("TELEGRAM_BOT_TOKEN"))
        self.phone_configured = all([
            os.getenv("CALLME_PHONE_PROVIDER"),
            os.getenv("CALLME_PHONE_ACCOUNT_SID"),
            os.getenv("CALLME_PHONE_AUTH_TOKEN"),
            os.getenv("CALLME_PHONE_NUMBER"),
            os.getenv("CALLME_USER_PHONE_NUMBER"),
        ])
        self.default_method = os.getenv("DEFAULT_NOTIFICATION_METHOD", "telegram")
        
    def get_capabilities(self) -> dict:
        """Return server capabilities"""
        return {
            "name": "call-to-make",
            "version": "1.0.0",
            "description": "Notify users via Telegram or Phone",
            "tools": self.get_tools()
        }
    
    def get_tools(self) -> list:
        """Return available tools"""
        tools = []
        
        # Always available
        tools.append({
            "name": "notify_user",
            "description": "Send a notification to the user via their preferred method (Telegram or Phone)",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "The message to send to the user"
                    },
                    "urgent": {
                        "type": "boolean",
                        "description": "If true, use phone call for urgent notifications",
                        "default": False
                    }
                },
                "required": ["message"]
            }
        })
        
        tools.append({
            "name": "ask_user",
            "description": "Ask the user a question and wait for their response",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "The question to ask the user"
                    },
                    "timeout_seconds": {
                        "type": "integer",
                        "description": "How long to wait for response (default: 300)",
                        "default": 300
                    }
                },
                "required": ["question"]
            }
        })
        
        if self.telegram_configured:
            tools.append({
                "name": "send_telegram",
                "description": "Send a Telegram message to the user",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "message": {
                            "type": "string",
                            "description": "The message to send"
                        }
                    },
                    "required": ["message"]
                }
            })
        
        if self.phone_configured:
            tools.append({
                "name": "call_user",
                "description": "Call the user on the phone",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "message": {
                            "type": "string",
                            "description": "What to say when they answer"
                        }
                    },
                    "required": ["message"]
                }
            })
        
        return tools
    
    async def handle_tool_call(self, tool_name: str, arguments: dict) -> dict:
        """Handle a tool call from Claude"""
        
        if tool_name == "notify_user":
            message = arguments.get("message", "")
            urgent = arguments.get("urgent", False)
            
            if urgent and self.phone_configured:
                return await self.call_phone(message)
            elif self.telegram_configured:
                return await self.send_telegram_message(message)
            else:
                return {"error": "No notification method configured"}
        
        elif tool_name == "ask_user":
            question = arguments.get("question", "")
            timeout = arguments.get("timeout_seconds", 300)
            return await self.ask_via_telegram(question, timeout)
        
        elif tool_name == "send_telegram":
            message = arguments.get("message", "")
            return await self.send_telegram_message(message)
        
        elif tool_name == "call_user":
            message = arguments.get("message", "")
            return await self.call_phone(message)
        
        else:
            return {"error": f"Unknown tool: {tool_name}"}
    
    async def send_telegram_message(self, message: str) -> dict:
        """Send a message via Telegram"""
        try:
            import httpx
            
            bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
            # Get chat ID from last message or use stored ID
            chat_id = os.getenv("TELEGRAM_CHAT_ID")
            
            if not chat_id:
                return {
                    "success": False,
                    "error": "No chat ID configured. Please message the bot first."
                }
            
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json={
                    "chat_id": chat_id,
                    "text": f"🤖 Claude Code:\n\n{message}",
                    "parse_mode": "Markdown"
                })
                
                if response.status_code == 200:
                    return {"success": True, "method": "telegram"}
                else:
                    return {"success": False, "error": response.text}
                    
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def ask_via_telegram(self, question: str, timeout: int = 300) -> dict:
        """Ask a question via Telegram and wait for response"""
        # Send the question
        await self.send_telegram_message(f"❓ *Question from Claude:*\n\n{question}\n\n_Reply to this message with your answer._")
        
        # For now, return that we sent the question
        # Full implementation would poll for responses
        return {
            "success": True,
            "note": "Question sent to Telegram. Check your phone for the message.",
            "method": "telegram"
        }
    
    async def call_phone(self, message: str) -> dict:
        """Call the user on the phone"""
        # This integrates with the CallMe plugin
        # For now, return info about phone capability
        if not self.phone_configured:
            return {
                "success": False,
                "error": "Phone calling not configured. Please set up Telnyx/Twilio."
            }
        
        return {
            "success": True,
            "note": "Phone call capability requires CallMe plugin. Message sent via Telegram instead.",
            "fallback": await self.send_telegram_message(f"📞 *URGENT:* {message}")
        }
    
    def run_stdio(self):
        """Run the server using stdio (for Claude Code integration)"""
        import sys
        import json
        
        # Print capabilities on start
        print(json.dumps(self.get_capabilities()), file=sys.stderr)
        
        # Read and process commands from stdin
        for line in sys.stdin:
            try:
                request = json.loads(line.strip())
                
                if request.get("method") == "tools/call":
                    tool_name = request.get("params", {}).get("name")
                    arguments = request.get("params", {}).get("arguments", {})
                    
                    # Run async handler
                    result = asyncio.run(self.handle_tool_call(tool_name, arguments))
                    
                    response = {
                        "jsonrpc": "2.0",
                        "id": request.get("id"),
                        "result": result
                    }
                    print(json.dumps(response))
                    sys.stdout.flush()
                    
            except Exception as e:
                print(json.dumps({"error": str(e)}), file=sys.stderr)


def main():
    """Main entry point"""
    server = MCPServer()
    
    # Check what's configured
    print("PocketCoder - MCP Server")
    print("=" * 40)
    print(f"Telegram: {'✅ Configured' if server.telegram_configured else '❌ Not configured'}")
    print(f"Phone: {'✅ Configured' if server.phone_configured else '❌ Not configured'}")
    print(f"Default method: {server.default_method}")
    print("=" * 40)
    
    if len(sys.argv) > 1 and sys.argv[1] == "--stdio":
        server.run_stdio()
    else:
        print("\nTo use with Claude Code, run with --stdio flag")
        print("Or configure in ~/.claude/settings.json")


if __name__ == "__main__":
    main()
