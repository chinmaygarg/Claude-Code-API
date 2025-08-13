#!/usr/bin/env python3
"""
Intelligent Task Router - Automatically selects the best model based on task complexity
"""

import re
import sys
import os
from typing import Optional, Dict, List, Tuple

# Add parent directory to path to import claude_wrapper
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from claude_wrapper import ClaudeCLI


class IntelligentClaude:
    """Intelligent Claude wrapper that automatically selects the best model for each task"""
    
    def __init__(self, default_model: str = "haiku"):
        self.claude = ClaudeCLI(default_model=default_model)
        self.usage_stats = {"haiku": 0, "sonnet": 0, "opus": 0}
        self.task_patterns = self._initialize_patterns()
    
    def _initialize_patterns(self) -> Dict[str, List[str]]:
        """Initialize task complexity patterns"""
        return {
            "simple": [
                r"what\s+is\s+\d+[\+\-\*\/]\d+",  # Math operations
                r"what.*capital.*of",              # Capital questions
                r"when.*born",                     # Birth dates
                r"how.*spell",                     # Spelling
                r"define\s+\w+",                   # Simple definitions
                r"yes.*or.*no",                    # Yes/no questions
            ],
            "medium": [
                r"explain.*briefly",               # Brief explanations
                r"list.*\d+",                     # List requests
                r"compare.*and",                  # Simple comparisons
                r"what.*difference.*between",     # Difference questions
                r"how.*to.*\w+",                  # How-to questions
                r"summarize",                     # Summaries
            ],
            "complex": [
                r"analyze.*in.*detail",           # Detailed analysis
                r"write.*story",                  # Creative writing
                r"create.*algorithm",             # Algorithm creation
                r"design.*system",                # System design
                r"implement.*\w+",                # Implementation requests
                r"explain.*pros.*cons",           # Pros and cons analysis
                r"compare.*contrast.*detail",     # Detailed comparisons
                r"research.*and.*provide",        # Research tasks
                r"write.*comprehensive",          # Comprehensive writing
                r"develop.*strategy",             # Strategy development
            ]
        }
    
    def _analyze_complexity(self, prompt: str) -> Tuple[str, str]:
        """Analyze prompt complexity and return complexity level and reasoning"""
        prompt_lower = prompt.lower()
        
        # Check for complex patterns first (most specific)
        for pattern in self.task_patterns["complex"]:
            if re.search(pattern, prompt_lower):
                return "complex", f"Matched complex pattern: {pattern}"
        
        # Check for medium patterns
        for pattern in self.task_patterns["medium"]:
            if re.search(pattern, prompt_lower):
                return "medium", f"Matched medium pattern: {pattern}"
        
        # Check for simple patterns
        for pattern in self.task_patterns["simple"]:
            if re.search(pattern, prompt_lower):
                return "simple", f"Matched simple pattern: {pattern}"
        
        # Fallback based on length and keywords
        if len(prompt) > 200:
            return "complex", "Long prompt (>200 characters)"
        elif len(prompt) > 50:
            return "medium", "Medium-length prompt (50-200 characters)"
        else:
            return "simple", "Short prompt (<50 characters)"
    
    def _select_model(self, complexity: str, force_model: Optional[str] = None) -> str:
        """Select the appropriate model based on complexity"""
        if force_model:
            return force_model
        
        model_mapping = {
            "simple": "haiku",    # Fast for simple tasks
            "medium": "sonnet",   # Balanced for medium tasks
            "complex": "sonnet"   # Most capable for complex tasks (using sonnet as opus might not be available)
        }
        
        return model_mapping.get(complexity, "haiku")
    
    def smart_ask(self, prompt: str, force_model: Optional[str] = None, 
                  explain_reasoning: bool = True) -> Dict[str, any]:
        """
        Ask Claude with automatic model selection based on task complexity
        
        Args:
            prompt: The question or task
            force_model: Override automatic model selection
            explain_reasoning: Whether to include reasoning in response
        
        Returns:
            Dictionary with response and metadata
        """
        # Analyze task complexity
        complexity, reasoning = self._analyze_complexity(prompt)
        selected_model = self._select_model(complexity, force_model)
        
        if explain_reasoning:
            print(f"🔍 Task Analysis:")
            print(f"   Complexity: {complexity}")
            print(f"   Reasoning: {reasoning}")
            print(f"   Selected Model: {selected_model}")
            print(f"   {'(Forced)' if force_model else '(Auto-selected)'}")
            print()
        
        # Get response from Claude
        result = self.claude.ask(prompt, model=selected_model)
        
        # Update usage stats
        if result["success"]:
            self.usage_stats[selected_model] += 1
        
        # Add metadata
        result.update({
            "complexity": complexity,
            "reasoning": reasoning,
            "selected_model": selected_model,
            "forced_model": force_model is not None
        })
        
        return result
    
    def smart_ask_simple(self, prompt: str, force_model: Optional[str] = None) -> str:
        """Simple version that returns just the response text"""
        result = self.smart_ask(prompt, force_model, explain_reasoning=False)
        return result["response"] if result["success"] else f"Error: {result['error']}"
    
    def batch_process(self, prompts: List[str], explain_each: bool = False) -> List[Dict[str, any]]:
        """Process multiple prompts with intelligent model selection"""
        results = []
        
        print(f"🔄 Processing {len(prompts)} prompts with intelligent routing...")
        print()
        
        for i, prompt in enumerate(prompts, 1):
            print(f"📝 Prompt {i}/{len(prompts)}: {prompt[:50]}...")
            
            result = self.smart_ask(prompt, explain_reasoning=explain_each)
            results.append({
                "prompt": prompt,
                "complexity": result["complexity"],
                "model": result["selected_model"],
                "success": result["success"],
                "response": result["response"],
                "error": result.get("error")
            })
            
            if not explain_each:
                print(f"   ✅ {result['selected_model']} model ({result['complexity']} task)")
            print()
        
        return results
    
    def get_usage_stats(self) -> Dict[str, any]:
        """Get usage statistics"""
        total = sum(self.usage_stats.values())
        
        return {
            "total_requests": total,
            "model_usage": self.usage_stats.copy(),
            "model_percentages": {
                model: round((count / total * 100), 1) if total > 0 else 0
                for model, count in self.usage_stats.items()
            }
        }
    
    def add_custom_pattern(self, complexity: str, pattern: str):
        """Add custom pattern for task complexity detection"""
        if complexity in self.task_patterns:
            self.task_patterns[complexity].append(pattern)
            print(f"✅ Added custom {complexity} pattern: {pattern}")
        else:
            print(f"❌ Invalid complexity level: {complexity}")
    
    def test_pattern_matching(self, test_prompts: List[str]):
        """Test pattern matching without making API calls"""
        print("🧪 Testing Pattern Matching:")
        print("-" * 50)
        
        for prompt in test_prompts:
            complexity, reasoning = self._analyze_complexity(prompt)
            model = self._select_model(complexity)
            
            print(f"Prompt: {prompt}")
            print(f"   Complexity: {complexity}")
            print(f"   Model: {model}")
            print(f"   Reasoning: {reasoning}")
            print()


def main():
    """Demonstrate the intelligent router"""
    # Initialize intelligent Claude
    intelligent_claude = IntelligentClaude()
    
    # Check if Claude CLI is available
    if not intelligent_claude.claude.is_available():
        print("❌ Claude CLI is not available. Please ensure it's installed and in your PATH.")
        return
    
    print("🧠 Intelligent Claude Router Demo")
    print("=" * 50)
    print()
    
    # Test prompts with varying complexity
    test_prompts = [
        # Simple tasks
        "What is 15 + 23?",
        "What's the capital of Japan?",
        "Define machine learning",
        
        # Medium tasks  
        "Explain Python briefly",
        "List 5 benefits of exercise",
        "Compare cats and dogs",
        
        # Complex tasks
        "Analyze the pros and cons of microservices architecture in detail",
        "Write a creative story about AI in the future",
        "Design a system for handling high-traffic web applications"
    ]
    
    # Batch process with intelligent routing
    results = intelligent_claude.batch_process(test_prompts, explain_each=True)
    
    # Display results summary
    print("📊 Results Summary:")
    print("-" * 50)
    
    for i, result in enumerate(results, 1):
        status = "✅" if result["success"] else "❌"
        print(f"{i}. {status} {result['model'].upper()} ({result['complexity']}) - {result['prompt'][:40]}...")
    
    print()
    
    # Show usage statistics
    stats = intelligent_claude.get_usage_stats()
    print("📈 Usage Statistics:")
    print(f"   Total Requests: {stats['total_requests']}")
    print(f"   Model Usage: {stats['model_usage']}")
    print(f"   Percentages: {stats['model_percentages']}")
    print()
    
    # Interactive demo
    print("🎯 Interactive Demo (type 'quit' to exit):")
    print("-" * 50)
    
    while True:
        try:
            user_prompt = input("Enter your question: ").strip()
            
            if user_prompt.lower() in ['quit', 'exit', 'q']:
                break
            
            if not user_prompt:
                continue
            
            result = intelligent_claude.smart_ask(user_prompt)
            
            if result["success"]:
                print(f"📝 Response: {result['response']}")
            else:
                print(f"❌ Error: {result['error']}")
            
            print()
        
        except KeyboardInterrupt:
            break
    
    print("👋 Goodbye!")


if __name__ == "__main__":
    main()