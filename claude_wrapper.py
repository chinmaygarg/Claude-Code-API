#!/usr/bin/env python3
"""
Claude CLI Wrapper - Python interface for Claude CLI
"""

import subprocess
import json
import sys
from typing import Optional, Dict, Any


class ClaudeCLI:
    """Wrapper class for interacting with Claude CLI"""
    
    def __init__(self, claude_cli_path: str = "claude", default_model: Optional[str] = None):
        """
        Initialize the Claude CLI wrapper
        
        Args:
            claude_cli_path: Path to the claude CLI executable (default: "claude")
            default_model: Default model to use (e.g., "sonnet-4", "haiku", "opus")
        """
        self.claude_cli_path = claude_cli_path
        self.default_model = default_model
    
    def ask(self, prompt: str, model: Optional[str] = None, timeout: Optional[int] = 60) -> Dict[str, Any]:
        """
        Send a prompt to Claude CLI and get the response
        
        Args:
            prompt: The prompt/question to send to Claude
            model: Model to use for this request (overrides default_model)
            timeout: Timeout in seconds (default: 60)
            
        Returns:
            Dict containing response and metadata
        """
        try:
            # Build command with model parameter if specified
            cmd = [self.claude_cli_path]
            
            # Use provided model, or fall back to default model
            selected_model = model or self.default_model
            if selected_model:
                cmd.extend(["--model", selected_model])
            
            cmd.append(prompt)
            
            # Run claude CLI with the prompt
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return {
                "success": result.returncode == 0,
                "response": result.stdout.strip(),
                "error": result.stderr.strip() if result.stderr else None,
                "return_code": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "response": "",
                "error": f"Request timed out after {timeout} seconds",
                "return_code": -1
            }
        except FileNotFoundError:
            return {
                "success": False,
                "response": "",
                "error": f"Claude CLI not found at path: {self.claude_cli_path}",
                "return_code": -1
            }
        except Exception as e:
            return {
                "success": False,
                "response": "",
                "error": str(e),
                "return_code": -1
            }
    
    def ask_simple(self, prompt: str, model: Optional[str] = None, timeout: Optional[int] = 60) -> str:
        """
        Send a prompt to Claude CLI and get just the response text
        
        Args:
            prompt: The prompt/question to send to Claude
            model: Model to use for this request (overrides default_model)
            timeout: Timeout in seconds (default: 60)
            
        Returns:
            Response text from Claude, or error message if failed
        """
        result = self.ask(prompt, model, timeout)
        if result["success"]:
            return result["response"]
        else:
            return f"Error: {result['error']}"
    
    def is_available(self) -> bool:
        """
        Check if Claude CLI is available and working
        
        Returns:
            True if Claude CLI is available, False otherwise
        """
        try:
            result = subprocess.run(
                [self.claude_cli_path, "--help"],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except:
            return False


def main():
    """Command line interface for the wrapper"""
    if len(sys.argv) != 2:
        print("Usage: python claude_wrapper.py 'your prompt here'")
        sys.exit(1)
    
    claude = ClaudeCLI()
    
    if not claude.is_available():
        print("Error: Claude CLI is not available. Please ensure it's installed and in your PATH.")
        sys.exit(1)
    
    prompt = sys.argv[1]
    result = claude.ask(prompt)
    
    if result["success"]:
        print(result["response"])
    else:
        print(f"Error: {result['error']}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()