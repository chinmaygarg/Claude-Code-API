#!/usr/bin/env python3
"""
Context-Aware Chatbot - Intelligent conversation management with context and model selection
"""

import sys
import os
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

# Add parent directory to path to import claude_wrapper
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from claude_wrapper import ClaudeCLI


class ContextAwareChatbot:
    """Advanced chatbot with conversation context, memory, and intelligent model selection"""
    
    def __init__(self, default_model: str = "haiku", max_context_turns: int = 5):
        self.claude = ClaudeCLI(default_model=default_model)
        self.conversation_history = []
        self.max_context_turns = max_context_turns
        self.session_start = datetime.now()
        self.user_preferences = {}
        self.stats = {
            "total_messages": 0,
            "context_used": 0,
            "model_usage": {}
        }
    
    def _should_use_context(self, user_input: str) -> bool:
        """Determine if context should be used for this input"""
        
        # Keywords that suggest the user is referring to previous conversation
        context_indicators = [
            "that", "it", "this", "what did", "you said", "you mentioned",
            "earlier", "before", "previous", "above", "previous response",
            "can you explain", "more about", "elaborate", "continue",
            "what about", "and also", "furthermore", "additionally"
        ]
        
        user_lower = user_input.lower()
        
        # Check for context indicators
        for indicator in context_indicators:
            if indicator in user_lower:
                return True
        
        # If conversation history exists and input is a follow-up question
        if (self.conversation_history and 
            (user_input.startswith(("What", "How", "Why", "Can you")) or
             len(user_input.split()) < 10)):  # Short questions often need context
            return True
        
        return False
    
    def _build_context(self, turns: int = None) -> str:
        """Build conversation context from recent history"""
        turns = turns or self.max_context_turns
        
        if not self.conversation_history:
            return ""
        
        # Get recent conversation turns
        recent_history = self.conversation_history[-turns:]
        
        context_parts = []
        for entry in recent_history:
            context_parts.append(f"User: {entry['user_input']}")
            context_parts.append(f"Assistant: {entry['response']}")
        
        return "\n".join(context_parts)
    
    def _select_model_for_conversation(self, user_input: str, use_context: bool) -> str:
        """Select appropriate model based on conversation needs"""
        
        user_lower = user_input.lower()
        
        # Complex conversation indicators
        complex_indicators = [
            "explain in detail", "analyze", "compare", "write", "create",
            "help me understand", "can you elaborate", "what are the implications",
            "pros and cons", "step by step", "comprehensive"
        ]
        
        # Creative conversation indicators
        creative_indicators = [
            "story", "poem", "creative", "imagine", "pretend", "write a",
            "make up", "invent", "design", "brainstorm"
        ]
        
        # Check for complex or creative tasks
        if any(indicator in user_lower for indicator in complex_indicators + creative_indicators):
            return "sonnet"
        
        # If using context (follow-up questions), use more capable model
        if use_context:
            return "sonnet"
        
        # Long inputs might need more capable model
        if len(user_input) > 100:
            return "sonnet"
        
        # Default to fast model for simple questions
        return None  # Use default
    
    def _save_to_history(self, user_input: str, response: str, model: str, 
                        used_context: bool, processing_time: float):
        """Save conversation turn to history"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "response": response,
            "model": model,
            "used_context": used_context,
            "processing_time": round(processing_time, 2)
        }
        
        self.conversation_history.append(entry)
        
        # Update statistics
        self.stats["total_messages"] += 1
        if used_context:
            self.stats["context_used"] += 1
        
        self.stats["model_usage"][model] = self.stats["model_usage"].get(model, 0) + 1
    
    def chat(self, user_input: str, force_context: Optional[bool] = None, 
            force_model: Optional[str] = None, explain_reasoning: bool = False) -> Dict[str, Any]:
        """
        Process user input and generate contextual response
        
        Args:
            user_input: User's message
            force_context: Force context usage (None for auto-detection)
            force_model: Force specific model usage
            explain_reasoning: Show reasoning for context/model selection
        
        Returns:
            Dictionary with response and metadata
        """
        import time
        start_time = time.time()
        
        # Determine context usage
        use_context = force_context if force_context is not None else self._should_use_context(user_input)
        
        # Select model
        selected_model = force_model or self._select_model_for_conversation(user_input, use_context)
        
        if explain_reasoning:
            print(f"🤖 Chatbot Reasoning:")
            print(f"   Context needed: {use_context}")
            print(f"   Selected model: {selected_model or self.claude.default_model}")
            print(f"   History length: {len(self.conversation_history)} turns")
            print()
        
        # Build prompt with context if needed
        if use_context and self.conversation_history:
            context = self._build_context()
            full_prompt = f"""Previous conversation:
{context}

Current user input: {user_input}

Please respond naturally, taking into account the conversation context."""
        else:
            full_prompt = user_input
        
        # Get response from Claude
        result = self.claude.ask(full_prompt, model=selected_model)
        
        processing_time = time.time() - start_time
        used_model = selected_model or self.claude.default_model or "haiku"
        
        # Save to conversation history
        if result["success"]:
            self._save_to_history(user_input, result["response"], used_model, use_context, processing_time)
        
        # Return enriched result
        result.update({
            "used_context": use_context,
            "selected_model": used_model,
            "processing_time": round(processing_time, 2),
            "conversation_length": len(self.conversation_history)
        })
        
        return result
    
    def get_conversation_summary(self) -> str:
        """Generate a summary of the current conversation"""
        if not self.conversation_history:
            return "No conversation history available."
        
        # Use sonnet for summarization task
        conversation_text = self._build_context(len(self.conversation_history))
        
        summary_prompt = f"""Please provide a concise summary of this conversation:

{conversation_text}

Summary:"""
        
        result = self.claude.ask_simple(summary_prompt, model="sonnet")
        return result
    
    def clear_context(self, keep_last_n: int = 0):
        """Clear conversation context, optionally keeping last N turns"""
        if keep_last_n > 0:
            self.conversation_history = self.conversation_history[-keep_last_n:]
        else:
            self.conversation_history = []
        
        print(f"🧹 Context cleared. Kept last {keep_last_n} turns.")
    
    def save_conversation(self, filename: str = None) -> str:
        """Save conversation to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"conversation_{timestamp}.json"
        
        conversation_data = {
            "metadata": {
                "session_start": self.session_start.isoformat(),
                "session_end": datetime.now().isoformat(),
                "total_turns": len(self.conversation_history),
                "statistics": self.get_statistics()
            },
            "conversation": self.conversation_history,
            "user_preferences": self.user_preferences
        }
        
        with open(filename, 'w') as f:
            json.dump(conversation_data, f, indent=2)
        
        print(f"💾 Conversation saved to {filename}")
        return filename
    
    def load_conversation(self, filename: str):
        """Load conversation from file"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            self.conversation_history = data.get("conversation", [])
            self.user_preferences = data.get("user_preferences", {})
            
            print(f"📂 Loaded conversation with {len(self.conversation_history)} turns")
        
        except Exception as e:
            print(f"❌ Error loading conversation: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get conversation statistics"""
        if not self.conversation_history:
            return {"message": "No conversation data available"}
        
        total_time = sum(entry["processing_time"] for entry in self.conversation_history)
        context_percentage = (self.stats["context_used"] / self.stats["total_messages"]) * 100
        
        return {
            "total_messages": len(self.conversation_history),
            "session_duration": str(datetime.now() - self.session_start),
            "context_usage": f"{self.stats['context_used']}/{self.stats['total_messages']} ({context_percentage:.1f}%)",
            "total_processing_time": round(total_time, 2),
            "avg_processing_time": round(total_time / len(self.conversation_history), 2),
            "model_usage": self.stats["model_usage"],
            "conversation_started": self.session_start.isoformat()
        }
    
    def set_user_preference(self, key: str, value: Any):
        """Set user preference"""
        self.user_preferences[key] = value
        print(f"✅ Set preference: {key} = {value}")
    
    def get_context_preview(self, turns: int = 3) -> str:
        """Get a preview of recent conversation context"""
        if not self.conversation_history:
            return "No conversation history"
        
        recent = self.conversation_history[-turns:]
        preview = []
        
        for entry in recent:
            timestamp = entry["timestamp"][:19]  # Remove microseconds
            preview.append(f"[{timestamp}] User: {entry['user_input'][:50]}...")
            preview.append(f"[{timestamp}] Bot ({entry['model']}): {entry['response'][:50]}...")
        
        return "\n".join(preview)


def create_demo_conversation():
    """Create an interactive demo conversation"""
    print("🤖 Context-Aware Chatbot Demo")
    print("=" * 50)
    
    # Initialize chatbot
    chatbot = ContextAwareChatbot(default_model="haiku", max_context_turns=3)
    
    # Check if Claude CLI is available
    if not chatbot.claude.is_available():
        print("❌ Claude CLI is not available. Please ensure it's installed and in your PATH.")
        return
    
    print("✅ Claude CLI is available")
    print()
    print("💬 Interactive Chatbot Session Started")
    print("Commands:")
    print("   /help     - Show commands")
    print("   /stats    - Show conversation statistics")
    print("   /context  - Show recent context")
    print("   /clear    - Clear conversation context")
    print("   /summary  - Get conversation summary")
    print("   /save     - Save conversation to file")
    print("   /quit     - Exit chatbot")
    print()
    print("Start chatting! (The bot will automatically use context when needed)")
    print("-" * 50)
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() == "/quit":
                break
            elif user_input.lower() == "/help":
                print("\n📋 Available Commands:")
                print("   /stats    - Show conversation statistics")
                print("   /context  - Show recent context")
                print("   /clear    - Clear conversation context")
                print("   /summary  - Get conversation summary")
                print("   /save     - Save conversation to file")
                print("   /quit     - Exit chatbot")
                continue
            elif user_input.lower() == "/stats":
                stats = chatbot.get_statistics()
                print("\n📊 Conversation Statistics:")
                for key, value in stats.items():
                    print(f"   {key}: {value}")
                continue
            elif user_input.lower() == "/context":
                preview = chatbot.get_context_preview()
                print(f"\n💭 Recent Context:\n{preview}")
                continue
            elif user_input.lower() == "/clear":
                chatbot.clear_context()
                continue
            elif user_input.lower() == "/summary":
                print("\n📝 Generating conversation summary...")
                summary = chatbot.get_conversation_summary()
                print(f"Summary: {summary}")
                continue
            elif user_input.lower() == "/save":
                filename = chatbot.save_conversation()
                continue
            
            # Process normal conversation
            result = chatbot.chat(user_input, explain_reasoning=False)
            
            if result["success"]:
                # Show response with metadata
                context_indicator = "🔗" if result["used_context"] else "🆕"
                model_indicator = result["selected_model"].upper()
                
                print(f"Bot ({context_indicator} {model_indicator}): {result['response']}")
            else:
                print(f"❌ Error: {result['error']}")
            
            print()
        
        except KeyboardInterrupt:
            break
        except EOFError:
            break
    
    # Final statistics
    print("\n" + "="*50)
    print("📊 Final Session Statistics:")
    stats = chatbot.get_statistics()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    # Ask to save conversation
    if chatbot.conversation_history:
        save_choice = input("\n💾 Save this conversation? (y/n): ").lower()
        if save_choice in ['y', 'yes']:
            chatbot.save_conversation()
    
    print("\n👋 Goodbye!")


def main():
    """Run the chatbot demo"""
    create_demo_conversation()


if __name__ == "__main__":
    main()