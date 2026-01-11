"""Wrapper for programmatic code generation CLI."""
import subprocess
import os
from pathlib import Path
from typing import Optional, Dict, List
from logger import setup_logger

logger = setup_logger(__name__)

class ClaudeCLIWrapper:
    """Manages Claude CLI sessions and interactions."""
    
    def __init__(self, cli_command: str = 'claude', workspace: str = None):
        """
        Initialize Claude CLI wrapper.
        
        Args:
            cli_command: Command to launch Claude CLI
            workspace: Working directory for the session
        """
        self.cli_command = cli_command
        self.workspace = workspace or os.getcwd()
        self.conversation_history: List[Dict[str, str]] = []
        
    def send_prompt(self, prompt: str, skip_permissions: bool = True) -> str:
        """
        Send a prompt to Claude CLI and get response.
        
        Args:
            prompt: The prompt to send to Claude
            skip_permissions: Whether to bypass permission checks
            
        Returns:
            Claude's response text
        """
        try:
            logger.info(f"Sending prompt to Claude: {prompt[:100]}...")
            
            # UI Design system prompt for amazing UIs
            ui_system_prompt = """When creating UI/web interfaces, follow these principles:

DESIGN SYSTEM:
- Use modern, premium design with glassmorphism, gradients, and subtle shadows
- Add smooth animations and micro-interactions (hover effects, transitions)
- Use a sophisticated color palette (not basic colors - use HSL-based palettes)
- Include dark mode support when possible
- Make it responsive and mobile-friendly

CSS FRAMEWORKS (in order of preference):
1. Tailwind CSS - Use utility classes for styling
2. Modern vanilla CSS with CSS variables, flexbox, grid
3. Include Google Fonts (Inter, Poppins, or similar modern fonts)

COMPONENT PATTERNS:
- Rounded corners (border-radius: 12px+)
- Subtle box shadows (shadow-lg, shadow-xl)
- Gradient backgrounds where appropriate
- Card-based layouts with proper spacing
- Modern button styles with hover states
- Clean input fields with focus states

ALWAYS:
- Create complete, working files
- Use semantic HTML5
- Add proper accessibility attributes
- Include pleasant color schemes
- Make the UI feel polished and premium

"""
            
            # Prepend UI prompt for UI-related requests
            ui_keywords = ['ui', 'website', 'page', 'html', 'frontend', 'interface', 'app', 'dashboard', 'form', 'button', 'design']
            if any(kw in prompt.lower() for kw in ui_keywords):
                enhanced_prompt = ui_system_prompt + "\n\nUSER REQUEST:\n" + prompt
            else:
                enhanced_prompt = prompt
            
            # Build command
            cmd = [self.cli_command, '--print']
            
            # Add permission skip for automation
            if skip_permissions:
                cmd.append('--dangerously-skip-permissions')
            
            # Add the prompt
            cmd.append(enhanced_prompt)
            
            # Execute Claude CLI in the workspace directory
            result = subprocess.run(
                cmd,
                cwd=self.workspace,
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes timeout
            )
            
            if result.returncode != 0:
                error_msg = result.stderr or "Unknown error"
                logger.error(f"Claude CLI error: {error_msg}")
                return f"Error: {error_msg}"
            
            response = result.stdout.strip()
            
            # Store in conversation history
            self.conversation_history.append({
                'role': 'user',
                'content': prompt
            })
            self.conversation_history.append({
                'role': 'assistant',
                'content': response
            })
            
            logger.info(f"Received response from Claude ({len(response)} chars)")
            return response
            
        except subprocess.TimeoutExpired:
            logger.error("Claude CLI timed out after 5 minutes")
            return "Error: Request timed out after 5 minutes"
        except FileNotFoundError:
            logger.error(f"Claude CLI not found: {self.cli_command}")
            return f"Error: Claude CLI not found at '{self.cli_command}'. Please check your installation."
        except Exception as e:
            logger.error(f"Error sending prompt to Claude: {e}")
            return f"Error communicating with Claude: {str(e)}"
    
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")
    
    def get_workspace_files(self) -> List[Path]:
        """
        Get list of files in workspace.
        
        Returns:
            List of file paths
        """
        workspace_path = Path(self.workspace)
        files = []
        
        for item in workspace_path.rglob('*'):
            if item.is_file() and not item.name.startswith('.'):
                files.append(item)
        
        return files
